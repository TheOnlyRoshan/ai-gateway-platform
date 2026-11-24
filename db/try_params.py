import psycopg

def tenant_usage(conn, tenant_id):
    query = 'select count(tenant_id) as number_of_requests, sum((input_tokens+output_tokens)) as total_tokens from requests where tenant_id = %s;'
    with conn.cursor() as cur:
        cur.execute(query, (tenant_id,))
        row = cur.fetchone()
    return row

#SQL Injection
def unsafe_tenant_usage(conn, tenant_id):
    query = f"select count(tenant_id) as number_of_requests, sum((input_tokens+output_tokens)) as total_tokens from requests where tenant_id ='{tenant_id}';"
    print("Unsafe SQL sent:",query)
    with conn.cursor() as cur:
        cur.execute(query)
        row = cur.fetchone()
    return row

conn_str = "dbname=gateway"
with psycopg.connect(conn_str) as conn:
    print("Acme usage:", tenant_usage(conn, "acme"))
    print("Attack string usage:", unsafe_tenant_usage(conn, "nobody' OR '1'='1"))



