import argparse, json, shutil, subprocess, os
from pathlib import Path
import pandas as pd
from etl.loaders import parse_aggregated_transaction_v2, parse_map_hover_transaction, parse_top_transaction
from etl.db import get_engine
def find_json_files(root: Path):
    return list(root.glob('**/*.json'))
def detect_json_type(obj):
    data = obj.get('data') if isinstance(obj, dict) else None
    if isinstance(data, dict) and ('transactionData' in data or 'transactiondata' in data):
        return 'aggregated'
    if isinstance(data, dict) and any(k in data for k in ('rank','top')):
        return 'top'
    if isinstance(data, dict) and any(k in data for k in ('hoverData','hover','mapData')):
        return 'map'
    # fallback simple checks
    if isinstance(data, dict):
        for v in data.values():
            if isinstance(v, dict) and ('metric' in v or 'amount' in v or 'count' in v):
                return 'map'
    if isinstance(data, list):
        sample = data[0] if data else {}
        if isinstance(sample, dict) and any(k in sample for k in ('rank','name','amount','count')):
            return 'top'
    return None
def write_df_to_sqlite(df, table, commit=False):
    if df is None or df.empty:
        print(f'No rows for {table}')
        return 0
    df = df.where(pd.notnull(df), None)
    if not commit:
        print(f'[dry-run] would write {len(df)} rows to {table}')
        print(df.head(3).to_string(index=False))
        return len(df)
    engine = get_engine()
    with engine.begin() as conn:
        df.to_sql(table, conn, index=False, if_exists='append', method='multi')
    print(f'Wrote {len(df)} rows to {table}')
    return len(df)
def normalize_and_route(df, jtype, path):
    if df is None or df.empty:
        return None, None
    df = df.copy()
    # ensure year/quarter columns
    if 'year' not in df.columns:
        df['year'] = None
    if 'quarter' not in df.columns:
        df['quarter'] = None
    if jtype == 'aggregated':
        out = pd.DataFrame()
        out['year'] = df['year']
        out['quarter'] = df['quarter']
        out['state'] = df.get('state')
        out['district'] = df.get('district')
        out['payment_category'] = df.get('payment_category')
        out['count'] = df.get('count')
        out['amount'] = df.get('amount')
        return 'aggregated_transaction', out
    if jtype == 'map':
        out = pd.DataFrame()
        out['year'] = df['year']
        out['quarter'] = df['quarter']
        out['state'] = df.get('state')
        out['district'] = df.get('district')
        out['total_amount'] = df.get('amount') if 'amount' in df.columns else df.get('total_amount')
        return 'map_map', out
    if jtype == 'top':
        out = pd.DataFrame()
        out['year'] = df['year']
        out['quarter'] = df['quarter']
        out['name'] = df.get('entity_name') if 'entity_name' in df.columns else df.get('name')
        out['total_amount'] = df.get('amount') if 'amount' in df.columns else df.get('total_amount')
        out['rank'] = df.get('rank')
        return 'top_map', out
    return None, None
def process_file(path, commit=False):
    try:
        j = json.loads(path.read_text(encoding='utf-8'))
    except Exception as e:
        print('failed to load', path, e)
        return {}
    jtype = detect_json_type(j)
    if not jtype:
        print('unknown json type for', path)
        return {}
    if jtype == 'aggregated':
        df = parse_aggregated_transaction_v2(j)
    elif jtype == 'map':
        df = parse_map_hover_transaction(j)
    else:
        df = parse_top_transaction(j)
    table, out = normalize_and_route(df, jtype, path)
    if table and out is not None:
        rows = write_df_to_sqlite(out, table, commit=commit)
        return {table: rows}
    return {}
def run_etl(root: Path, commit=False):
    files = find_json_files(root)
    summary = {}
    for p in files:
        print('processing', p)
        s = process_file(p, commit=commit)
        for k,v in s.items():
            summary[k] = summary.get(k,0)+v
    print('summary', summary)
    return summary
if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--sample-run', action='store_true')
    parser.add_argument('--source-path', type=str)
    parser.add_argument('--commit', action='store_true')
    args = parser.parse_args()
    if args.sample_run:
        root = Path('tests')
    elif args.source_path:
        root = Path(args.source_path)
    else:
        print('provide --sample-run or --source-path')
        raise SystemExit(1)
    run_etl(root, commit=args.commit)
