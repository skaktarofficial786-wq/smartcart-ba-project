"""Run every labelled query in sql/smartcart_queries.sql against data/smartcart.db and write sql/SQL_RESULTS.md.
Run: python src/run_sql_queries.py   (needs data/smartcart.db, created by generate_data.py)"""
import re,sqlite3,pathlib,pandas as pd
root=pathlib.Path(__file__).resolve().parent.parent
sql=(root/'sql'/'smartcart_queries.sql').read_text()
body=sql.split('-- ---------- PART B')[1]
parts=re.split(r'-- @(\w+) ',body)
con=sqlite3.connect(root/'data'/'smartcart.db')
out=['# SQL results','','Output of every labelled query in `smartcart_queries.sql` on the synthetic dataset (first 15 rows shown).','']
for i in range(1,len(parts),2):
    key,q=parts[i],parts[i+1].split('-- ----------')[0]
    title,stmt=q.split('\n',1)
    df=pd.read_sql(stmt,con)
    out+=[f'## {key}: {title.strip()}','',df.head(15).to_markdown(index=False),'']
    print('ran',key,len(df),'rows')
(root/'sql'/'SQL_RESULTS.md').write_text('\n'.join(out))
