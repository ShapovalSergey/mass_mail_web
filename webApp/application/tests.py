import psycopg2



def get_db_connection_local():
        conn = psycopg2.connect(host='ip',
                                database='mail_sender',
                                user='login',
                                password='password')
        return conn

def get_db_connection_server():
        conn = psycopg2.connect(host='ip',
                                database='name',
                                user='login',
                                password='password',
                                options='-c search_path=schema_name')
        return conn

i=1
conn_main = get_db_connection_server()
cur_main = conn_main.cursor()
conn_local = get_db_connection_local()
cur_local = conn_local.cursor()

cur_local.execute("SELECT id, id_item_id, id_task_id from \"ItemTask\"")
find_result = cur_local.fetchall()
for fr in find_result:
    #cur_main.execute("insert into user_entity (id, email, email_constraint, email_verified, enabled, federation_link, realm_id, username, created_timestamp, not_before) values ('"+str(i)+"','"+fr[0].strip()+"@domain.ru', '"+fr[0].strip()+"@domain.ru', false, true,'b6a6e3c9-6449-4df0-8fc1-9a3764f981eb', '519ed6f0-74a1-4b51-bf7d-240f269023e5', '"+fr[0].strip()+"', 1740714865417,0);")
    cur_main.execute("insert into \"ItemTask\" (id, id_item_id, id_task_id) values ("+str(fr[0]).strip()+",'"+str(fr[1]).strip()+"','"+str(fr[2]).strip()+"')")
    conn_main.commit()

