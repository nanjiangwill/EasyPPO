#!/usr/bin/env python3
"""List run021 step-200 evaluation and training-policy-window trials or render one complete text trace using Python's stdlib and the Zstandard CLI."""
import argparse
import csv
import gzip
import json
import subprocess
import shutil
from contextlib import contextmanager
import re
from pathlib import Path


@contextmanager
def open_text(path):
    if path.suffix == '.zst':
        if shutil.which('zstd') is None:
            raise SystemExit('Install the Zstandard CLI (zstd) to read .zst files.')
        process = subprocess.Popen(['zstd', '-q', '-d', '-c', '--', str(path)],
                                   stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                   text=True, encoding='utf-8')
        try:
            yield process.stdout
        finally:
            process.stdout.close()
            if process.poll() is None:
                process.terminate()
            process.wait()
    else:
        with gzip.open(path, 'rt') as text:
            yield text


def code_block(value):
    text = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False, indent=2)
    fence = '`' * max(3, 1 + max((len(s) for s in re.findall(r'`+', text)), default=0))
    return f'{fence}text\n{text}\n{fence}\n'


def render(record, view):
    parts = [f'# {record["task_name"]}\n', f'Trial: `{record["trial_id"]}`\n',
             f'Role: `{record["role"]}`. Training-batch membership: `{record["training_membership"]}`.\n',
             '## Selection and provenance\n', code_block(record['selection']),
             '## Outcome\n', code_block({
                 'result': record['result'], 'trace_stats': record['trace_stats'],
                 'derived_effective_reward_if_eligible': record['derived_effective_reward_if_eligible'],
                 'redactions': record['redactions'],
             })]
    if view in ('all', 'model'):
        for segment in record['actor_segments']:
            parts += [f'## Actor segment {segment["segment"]}\n', '### Context\n',
                      code_block(segment['context_text']), '### Complete response stream\n',
                      code_block(segment['response_text'])]
        parts += ['## Model-call metadata and policy versions\n', code_block(record['model_calls'])]
    if view in ('all', 'actions'):
        harbor = record.get('harbor_trajectory') or {}
        for step in harbor.get('steps', []):
            parts += [f'## Recorded step {step["step_id"]}: {step.get("source", "unknown")}\n']
            for key in ('reasoning_content', 'message', 'tool_calls', 'observation'):
                if step.get(key) is not None:
                    parts += [f'### {key}\n', code_block(step[key])]
    if view == 'all' and record.get('recorded_final_messages') is not None:
        parts += ['## Recorded final messages\n', code_block(record['recorded_final_messages'])]
    if record.get('exception_text'):
        parts += ['## Exception log\n', code_block(record['exception_text'])]
    for name, text in record['verifier_files'].items():
        parts += [f'## {name}\n', code_block(text)]
    if record.get('trial_log'):
        parts += ['## Trial log\n', code_block(record['trial_log'])]
    return '\n'.join(parts)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--directory', type=Path, default=Path('.'), help='Directory containing downloaded release assets')
    parser.add_argument('--task', help='Filter task names by substring')
    parser.add_argument('--role', choices=['train', 'eval'], help='Filter the index by trace role')
    parser.add_argument('--trial', help='Exact trial_id from the index')
    parser.add_argument('--limit', type=int, default=20, help='Maximum index rows to display')
    parser.add_argument('--output', type=Path, help='Write the selected trace to Markdown')
    parser.add_argument('--json', action='store_true', help='Write the original exported JSON record instead of Markdown')
    parser.add_argument('--view', choices=['all', 'model', 'actions'], default='all')
    args = parser.parse_args()
    with gzip.open(args.directory / 'run021-step200-index.csv.gz', 'rt', newline='') as file:
        rows = csv.DictReader(file)
        if args.trial:
            matches = [row for row in rows if row['trial_id'] == args.trial]
            if len(matches) != 1:
                parser.error(f'Expected one matching trial, found {len(matches)}')
            selected = matches[0]
        else:
            count = 0
            for row in rows:
                if args.role and args.role != row['role']:
                    continue
                if args.task and args.task not in row['task_name']:
                    continue
                print('\t'.join(row[k] for k in ['trial_id', 'role', 'task_name', 'exit_status',
                                                'derived_effective_reward_if_eligible', 'asset']))
                count += 1
                if count >= args.limit:
                    break
            return
    source = args.directory / selected['asset']
    if not source.exists():
        parser.error(f'Download the required release asset: {selected["asset"]}')
    record = None
    with open_text(source) as file:
        for line_number, line in enumerate(file, 1):
            if line_number == int(selected['line_in_asset']):
                record = json.loads(line)
                break
    if record is None or record['trial_id'] != args.trial:
        parser.error('The trace asset does not match the index')
    text = json.dumps(record, ensure_ascii=False, indent=2) if args.json else render(record, args.view)
    if args.output:
        args.output.write_text(text, encoding='utf-8')
        print(f'Wrote {args.output}')
    else:
        print(text)


if __name__ == '__main__':
    main()
