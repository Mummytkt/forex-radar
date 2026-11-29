"""
Entry point for the Forex Radar backend.

Analysis data now comes from TradingView Pine Script webhooks (POST /api/tv-webhook)
instead of the Twelve Data API polling scheduler.

Usage:
  python main.py            # Start API server (normal mode)
  python main.py --dry-run  # Disable Telegram, log alerts to console only
"""

from __future__ import annotations

import argparse
import asyncio
import json
import logging
import sys
from datetime import datetime, timezone

import uvicorn
from apscheduler.schedulers.asyncio import AsyncIOScheduler

from config import load_config
from state.db import get_connection, bootstrap_schema
from api.app import app as fastapi_app
from alerts.price_monitor import run_price_check
from alerts.billing_cycle import run_billing_cycle
from alerts.backup import run_backup
from alerts.image_backup import run_image_backup
from alerts.feed_monitor import run_feed_check
from alerts.reminders import run_reminders
from alerts.news import refresh_calendar, run_news_summary, run_news_reminders
from alerts.job_digest import run_job_digest, ensure_webhook as ensure_jobs_webhook


def setup_logging(level: str) -> None:
    logging.basicConfig(
        level=getattr(logging, level.upper(), logging.INFO),
        format="%(asctime)s %(levelname)-8s %(name)s — %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        handlers=[logging.StreamHandler(sys.stdout)],
    )
    # httpx logs every request URL at INFO, and Telegram URLs contain the bot
    # token — keep it out of the logs (warnings/errors still show).
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("httpcore").setLevel(logging.WARNING)


async def main(dry_run: bool = False) -> None:
    config = load_config()
    if dry_run:
        config.telegram_enabled = False

    setup_logging(config.log_level)
    logger = logging.getLogger(__name__)

    conn = get_connection(config.db_path)
    bootstrap_schema(conn)

    # Instrument list from the DB (owner-editable), plus instruments added since
    # it was saved and the Deriv synthetics that have reported.
    from state.instruments import load_instruments
    load_instruments(conn, config)

    # One-time (2026-10-22): Internal H4 breakouts are off by default; clear old
    # Internal choices (the switches didn't visibly move before) so everyone
    # starts on External only.
    if not conn.execute("SELECT 1 FROM user_config WHERE key = 'internal_default_off_1'").fetchone():
        conn.execute("DELETE FROM user_config WHERE key = 'pref_alert_internal' OR key LIKE 'pref_alert_internal:%'")
        conn.execute("INSERT OR REPLACE INTO user_config (key, value) VALUES ('internal_default_off_1', '1')")
        conn.commit()

    # One-time: Deriv synthetic journal trades are counted in plain points (the price
    # move); earlier entries were counted in 0.0001 steps (2026-10-22).
    if not conn.execute("SELECT 1 FROM user_config WHERE key = 'journal_synth_points_1'").fetchone():
        import re as _re
        try:
            for jid, inst, d, en, ex in conn.execute(
                    "SELECT id, instrument, direction, entry_price, exit_price FROM journal_entries "
                    "WHERE entry_price IS NOT NULL AND exit_price IS NOT NULL").fetchall():
                if _re.match(r"^(VOLATILITY|JUMP|BOOM|CRASH|STEP|RANGE|DEX)", _re.sub(r"\s+", "_", (inst or "").upper())):
                    pts = (ex - en) if (d or "").lower() == "buy" else (en - ex)
                    conn.execute("UPDATE journal_entries SET pips = ? WHERE id = ?", (round(pts, 2), jid))
        except Exception:
            pass   # no journal yet
        conn.execute("INSERT OR REPLACE INTO user_config (key, value) VALUES ('journal_synth_points_1', '1')")
        conn.commit()

    # One-time: forget chart pictures saved before half-empty charts stopped being
    # cached (2026-10-21), so they are redrawn from the full candle history.
    if not conn.execute("SELECT 1 FROM user_config WHERE key = 'chart_cache_reset_1'").fetchone():
        try:
            conn.execute("UPDATE alert_levels SET file_d = NULL, file_h4 = NULL")
        except Exception:
            pass   # table not created yet: nothing cached
        conn.execute("INSERT OR REPLACE INTO user_config (key, value) VALUES ('chart_cache_reset_1', '1')")
        conn.commit()
    logger.info("Loaded %d instruments from DB config.", len(config.instruments))

    # Load JWT secret — create a random one if missing, so tokens are never
    # signed with a guessable fallback.
    jwt_row = conn.execute("SELECT value FROM user_config WHERE key = 'jwt_secret'").fetchone()
    if jwt_row and jwt_row[0]:
        fastapi_app.state.jwt_secret = jwt_row[0]
    else:
        import secrets as _secrets
        new_secret = _secrets.token_hex(32)
        conn.execute(
            "INSERT OR REPLACE INTO user_config (key, value, updated_at) VALUES ('jwt_secret', ?, datetime('now'))",
            (new_secret,),
        )
        conn.commit()
        fastapi_app.state.jwt_secret = new_secret
        logger.warning("No JWT secret found — generated a new one (existing sessions must sign in again).")

    # Auth check
    user_count = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    fastapi_app.state.auth_enabled = user_count > 0

    # Seed owner's telegram_chat_id from env var so the per-user alert filter applies to them.
    # Runs every startup — idempotent (only writes when the column is still NULL).
    if config.telegram_chat_id:
        conn.execute(
            "UPDATE users SET telegram_chat_id = ? WHERE role = 'OWNER' AND (telegram_chat_id IS NULL OR telegram_chat_id = '')",
            (config.telegram_chat_id,),
        )
        conn.commit()

    # Attach shared state to the API
    fastapi_app.state.conn = conn
    fastapi_app.state.config = config

    logger.info("Forex Radar started — listening for TradingView webhooks on /api/tv-webhook")

    # Price alert monitor — runs every 5 minutes, independent of bias alert system
    scheduler = AsyncIOScheduler()
    scheduler.add_job(
        run_price_check,
        "interval",
        minutes=5,
        kwargs={"db_path": config.db_path, "config": config},
        id="price_monitor",
        name="Price level alert monitor",
        misfire_grace_time=60,
    )
    scheduler.add_job(
        run_billing_cycle,
        "interval",
        hours=6,
        kwargs={"db_path": config.db_path, "config": config},
        id="billing_cycle",
        name="Subscription renewal + trial charge + commission release",
        misfire_grace_time=600,
    )
    scheduler.add_job(
        run_backup,
        "cron",
        hour=2, minute=30,  # 02:30 UTC daily — between H4 closes, quiet time
        kwargs={"db_path": config.db_path, "config": config},
        id="daily_backup",
        name="Daily database backup (local + encrypted off-site to owner Telegram)",
        misfire_grace_time=3600,
    )
    scheduler.add_job(
        run_image_backup,
        "cron",
        day_of_week="sun", hour=3, minute=30,  # Sundays 03:30 UTC — markets closed, between H4 closes
        kwargs={"db_path": config.db_path, "config": config},
        id="weekly_image_backup",
        name="Weekly off-site copy of new Entry Tester chart images (owner Telegram)",
        misfire_grace_time=6 * 3600,
    )
    scheduler.add_job(
        run_feed_check,
        "interval",
        minutes=30,
        kwargs={"db_path": config.db_path, "config": config},
        id="feed_monitor",
        name="TradingView feed health (warns owner when a pair goes silent)",
        misfire_grace_time=600,
    )
    scheduler.add_job(
        run_reminders,
        "interval",
        hours=6,
        kwargs={"db_path": config.db_path, "config": config},
        id="subscription_reminders",
        name="Renewal / trial-ending / access-ended reminders to subscribers' Telegram",
        misfire_grace_time=1800,
    )
    scheduler.add_job(
        refresh_calendar,
        "interval",
        hours=3,
        next_run_time=datetime.now(timezone.utc),   # also once at startup
        kwargs={"db_path": config.db_path, "config": config},
        id="news_calendar",
        name="High-impact news calendar refresh",
        misfire_grace_time=1800,
    )
    scheduler.add_job(
        run_news_summary,
        "cron",
        hour=6, minute=2,   # 07:02 WAT, after the 06:00 refresh window, away from H4 closes
        kwargs={"db_path": config.db_path, "config": config},
        id="news_summary",
        name="Morning high-impact news summary to subscribers",
        misfire_grace_time=3 * 3600,
    )
    scheduler.add_job(
        run_news_reminders,
        "interval",
        minutes=5,
        kwargs={"db_path": config.db_path, "config": config},
        id="news_reminders",
        name="30-minutes-before high-impact news reminders",
        misfire_grace_time=240,
    )
    # Owner, 2026-11-29: on the assistant bot only the Morning Brief (with its AI and market news) and the
    # market news alerts run. Paused until she asks: job digest, LinkedIn coach (and its flyer prompts),
    # routine nudges, job checklist, LinkedIn review, evening "did you post?" check. Set False to bring them back.
    ASSISTANT_PAUSED = True
    if not ASSISTANT_PAUSED:
      scheduler.add_job(
        run_job_digest,
        "cron",
        hour=7, minute=30,   # 08:30 WAT: after the school run, she applies through the morning (owner, 2026-11-19)
        kwargs={"db_path": config.db_path, "config": config, "scheduled": True},   # skipped while JOB_HUNT_PAUSED
        id="job_digest",
        name="Owner's Job Hunt digest (separate Telegram bot)",
        misfire_grace_time=3 * 3600,
    )
    # LinkedIn coach on the same bot (owner request 2026-11-20): post 08:00, tasks 13:05, evening 19:00 WAT,
    # review Sunday 18:10 WAT. Server times are UTC; 12:05 avoids the 12:00 H4 close.
    from alerts.linkedin_coach import run_linkedin_slot, run_linkedin_review
    # Moved 2026-11-23 to fit the owner's daily routine: post 07:00, comment/connect 12:00, evening 19:00 WAT
    for slot, hh, mm in (() if ASSISTANT_PAUSED else (("morning", 6, 0), ("afternoon", 11, 1), ("evening", 18, 0))):
        scheduler.add_job(
            run_linkedin_slot, "cron", hour=hh, minute=mm,
            kwargs={"db_path": config.db_path, "config": config, "slot": slot},
            id=f"linkedin_{slot}", name=f"Owner's LinkedIn coach ({slot})", misfire_grace_time=3 * 3600,
        )
    # Morning Brief (owner request 2026-11-22): world/Nigeria news, word of the day, viral-post searches.
    # 06:10 UTC = 07:10 WAT, evening check 18:30 UTC = 19:30 WAT. Not paused with the job hunt.
    from alerts.morning_brief import run_morning_brief
    for bid, hh, mm, ev in (("morning_brief", 5, 0, False),) + (() if ASSISTANT_PAUSED else (("evening_check", 18, 30, True),)):   # brief 06:00 WAT
        scheduler.add_job(
            run_morning_brief, "cron", hour=hh, minute=mm,
            kwargs={"db_path": config.db_path, "config": config, "evening": ev},
            id=bid, name=f"Owner's {bid.replace('_', ' ')}", misfire_grace_time=3 * 3600,
        )
    # High-impact market news for her instruments, through the day on the main bot (owner request 2026-11-24)
    from alerts.market_news import run_market_alerts
    scheduler.add_job(run_market_alerts, "interval", minutes=15, kwargs={"db_path": config.db_path, "config": config},
                      id="market_news_alerts", name="Owner's market news alerts", misfire_grace_time=600,
                      max_instances=1, coalesce=True)
    # The owner's daily routine (2026-11-23): one nudge per block, see alerts/routine.py
    from alerts.routine import run_routine, SLOTS as ROUTINE_SLOTS
    for slot, hh, mm, _ in (() if ASSISTANT_PAUSED else ROUTINE_SLOTS):
        scheduler.add_job(
            run_routine, "cron", hour=hh, minute=mm,
            kwargs={"db_path": config.db_path, "config": config, "slot": slot},
            id=f"routine_{slot}", name=f"Owner's routine ({slot})", misfire_grace_time=3600,
        )
    # Weekly forward-test results of the owner's followed trades (2026-11-23): Sundays 18:20 WAT, main bot
    from alerts.forward_report import run_weekly_report
    scheduler.add_job(run_weekly_report, "cron", day_of_week="sun", hour=17, minute=20,
                      kwargs={"db_path": config.db_path, "config": config},
                      id="forward_report", name="Owner's weekly forward-test results", misfire_grace_time=6 * 3600)
    # Auto-check data (2026-11-23): EURUSD minute candles 2019-12 → today, fetched a few days a minute (the free
    # source throttles bursts), cached on the volume for Quick Backtest's Auto-check
    from api.autobacktest import run_prefetch
    scheduler.add_job(run_prefetch, "interval", minutes=1, kwargs={"config": config}, id="candle_prefetch",
                      name="EURUSD minute candles download", misfire_grace_time=60, max_instances=1, coalesce=True)
    from alerts.job_checklist import run_checklist_nudge
    if not ASSISTANT_PAUSED:
      scheduler.add_job(
        run_checklist_nudge, "cron", hour=15, minute=2,     # 16:02 WAT, only when steps are left
        kwargs={"db_path": config.db_path, "config": config},
        id="job_checklist_nudge", name="Owner's job checklist nudge", misfire_grace_time=3 * 3600,
    )
    if not ASSISTANT_PAUSED:
      scheduler.add_job(
        run_linkedin_review, "cron", day_of_week="sun", hour=17, minute=10,
        kwargs={"db_path": config.db_path, "config": config},
        id="linkedin_review", name="Owner's LinkedIn weekly review", misfire_grace_time=6 * 3600,
    )
    scheduler.start()
    if config.jobs_bot_token:
        asyncio.create_task(ensure_jobs_webhook(config))
    # Button taps ("📊 View chart") reach /api/telegram/update only if the webhook allows them
    if config.telegram_enabled and config.telegram_bot_token:
        from alerts.telegram import ensure_button_updates
        asyncio.create_task(ensure_button_updates(config.telegram_bot_token, config.telegram_webhook_secret))
        # The bot's Menu button: /board, /pricealerts, /confirmations, /news, /help …
        from alerts.bot_menu import setup_bot_menu
        asyncio.create_task(setup_bot_menu(config.telegram_bot_token))
    logger.info("Price monitor + billing cycle + daily backup + feed monitor + reminders + news started")

    # If anything ever blocks the server for 2 minutes, restart it (2026-11-26)
    if not dry_run:
        from api.watchdog import start as start_watchdog
        start_watchdog(asyncio.get_running_loop())

    server = uvicorn.Server(
        uvicorn.Config(
            fastapi_app, host="0.0.0.0", port=8080,
            log_level="warning", loop="asyncio",
            timeout_keep_alive=300,
        )
    )
    try:
        await server.serve()
    except (KeyboardInterrupt, SystemExit):
        logger.info("Shutting down…")
    finally:
        scheduler.shutdown(wait=False)
        conn.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Forex Radar — TradingView webhook backend")
    parser.add_argument("--dry-run", action="store_true", help="Disable Telegram alerts")
    args = parser.parse_args()
    asyncio.run(main(dry_run=args.dry_run))
