"""Runs the ERP's scheduled management commands inside the `scheduler` container (one instance only).

Times are India Standard Time. Each job runs at most once per slot; a failing job is logged and retried at its next slot,
never blocking the others. Add or change jobs in JOBS below.
"""
import os
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone

IST = timezone(timedelta(hours=5, minutes=30))

# (name, command, schedule) — schedule is ('daily', 'HH:MM') or ('every', minutes)
JOBS = [
    ('expire temporary access', ['expire_temporary_access'], ('every', 15)),
    ('reassign unavailable work', ['reassign_unavailable_work'], ('every', 30)),
    ('purge auth limits', ['purge_auth_limits'], ('daily', '02:30')),
    ('report packs', ['send_report_packs'], ('daily', '07:00')),
    ('work reminders', ['send_reminders'], ('daily', '09:00')),
]
if os.environ.get('SCHEDULER_MAINTENANCE_USER'):
    JOBS.append(('preventive maintenance', ['open_due_maintenance', '--user', os.environ['SCHEDULER_MAINTENANCE_USER']], ('daily', '06:00')))


def slot(now, schedule):
    """Key of the current slot, or None when the job is not due now."""
    kind, value = schedule
    if kind == 'every':
        minute = (now.hour * 60 + now.minute) // value
        return f'{now:%Y-%m-%d}/{minute}'
    hh, mm = map(int, value.split(':'))
    return f'{now:%Y-%m-%d}' if (now.hour, now.minute) >= (hh, mm) else None


def log(msg):
    print(f'{datetime.now(IST):%Y-%m-%d %H:%M:%S} scheduler: {msg}', flush=True)


def main():
    done = {}
    # Do not fire every daily job on the first minute after a deploy: daily jobs whose time has already passed today
    # are treated as done (they ran before the restart, or will run tomorrow).
    now = datetime.now(IST)
    for name, _, schedule in JOBS:
        if schedule[0] == 'daily':
            done[name] = slot(now, schedule)
    log('started with jobs: ' + ', '.join(j[0] for j in JOBS))
    while True:
        now = datetime.now(IST)
        for name, command, schedule in JOBS:
            key = slot(now, schedule)
            if key and done.get(name) != key:
                done[name] = key
                started = time.monotonic()
                result = subprocess.run([sys.executable, 'manage.py', *command], capture_output=True, text=True)
                out = (result.stdout + result.stderr).strip().replace('\n', ' | ')[-500:]
                log(f'{name}: exit {result.returncode} in {time.monotonic() - started:.1f}s {out}')
        time.sleep(30)


if __name__ == '__main__':
    main()
