import argparse
import sqlite3
from pathlib import Path

def print_tasks(rows):
    if not rows:
        print("没有符合条件的任务。")
        return

    for task_id, title, priority, status, comment, ddl in rows:
        checkbox = "[x]" if status else "[ ]"
        priority_mark = " ★" if priority else ""
        print(f"{checkbox} #{task_id}{priority_mark}  {title}")

        details = []
        if ddl:
            details.append(f"截止 {ddl}")
        if comment:
            details.append(f"备注：{comment}")
        if details:
            print("    " + " · ".join(details))

DB_PATH = Path(__file__).resolve().parent / "todo.db"
con = sqlite3.connect(DB_PATH)
cur = con.cursor()
cur.execute("CREATE TABLE IF NOT EXISTS todo(id INTEGER PRIMARY KEY, title NOT NULL, priority INTEGER NOT NULL DEFAULT 0,status INTEGER NOT NULL DEFAULT 0, comment, ddl) ")
# 0: haven't done

parser = argparse.ArgumentParser(prog="todo")
subparser = parser.add_subparsers(dest='command')

parser_add = subparser.add_parser('add', help='add new todo')
parser_add.add_argument('title', help='give a new todo\'s title')
parser_add.add_argument('-p', help='set the task high priority', action='store_const', const=1,  dest='priority', default=0)
parser_add.add_argument('-c', help='give comments on this task', dest='comment')
parser_add.add_argument('-d', help='if task have ddl', dest='ddl')

parser_list = subparser.add_parser("list", help = 'list todo')
parser_list.add_argument('-a', help='list all todos', action='store_true')
parser_list.add_argument('-p', help='list only prior todo', action='store_true')

args = parser.parse_args()

match args.command:
    case 'add':
        # int主键自动变为rowid别名,自己会加
        cur.execute("INSERT INTO todo (title, priority, comment, ddl) VALUES (?, ?, ?, ?)", (args.title, args.priority, args.comment, args.ddl))
        print("已创建为任务#", cur.lastrowid)
    case 'list':
        # 暂时没有学明白怎么实现参数的重叠效果
        if args.a:
            res = cur.execute("SELECT * FROM todo ORDER BY priority DESC, id").fetchall()
            if res:
                print_tasks(res)
            else:
                print("no todo by now")
        if args.p:
            res = cur.execute("SELECT * FROM todo WHERE priority==1").fetchall()
            print_tasks(res)

con.commit()
con.close()

# https://docs.python.org/zh-cn/3.11/library/argparse.html
