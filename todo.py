import argparse
import sqlite3
import sys
from datetime import date, datetime
from pathlib import Path

# 说明: 在python高版本中放弃了对sqlite的date类型转TEXT类型储存(因为sqlite没有date类型)，因此可以手动声明最佳，注意这样以后从数据库取出的就是TEXT类型，还需要手动date.fromisoformat(ddl)转化
sqlite3.register_adapter(date, lambda d: d.isoformat())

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

def ddl_date_parser(s: str) -> date:
    s = s.strip()
    try:
        return date.fromisoformat(s)
    except ValueError:
        pass

    try:
        dt = datetime.strptime(s, "%m%d")
        return dt.replace(year=date.today().year).date()
    except ValueError:
        pass

    raise ValueError(f"无法解析日期: {s!r}")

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

parser_list = subparser.add_parser("list", help = 'list todo that haven\'t been done')
parser_list.add_argument('-a', help='list all todos', action='store_true')
parser_list.add_argument('-p', help='list only prior todo', action='store_true')

parser_done = subparser.add_parser('done', help='mark one todo done')
parser_done.add_argument('id', help='todo id', type=int)

args = parser.parse_args()

match args.command:
    case 'add':
        if args.priority and cur.execute("SELECT COUNT(*) FROM todo WHERE priority==1 AND status==0").fetchone()[0] >= 3:
            print("已到优先任务上限，请先完成其他优先任务或调整优先级")
            res = cur.execute("SELECT * FROM todo WHERE priority==1").fetchall()
            print_tasks(res)
            sys.exit(1)
        ddl = ddl_date_parser(args.ddl) if args.ddl is not None else None
        # int主键自动变为rowid别名,自己会加
        cur.execute("INSERT INTO todo (title, priority, comment, ddl) VALUES (?, ?, ?, ?)", (args.title, args.priority, args.comment, ddl))
        print("已创建为任务#", cur.lastrowid)
    case 'list':
        # 暂时没有学明白怎么实现参数的重叠效果，以及如果没有参数就只显示未完成的，这里的实现逻辑肯定有问题，不过list目前够用
        if args.a:
            res = cur.execute("SELECT * FROM todo ORDER BY priority DESC, id").fetchall()
            if res:
                print_tasks(res)
            else:
                print("no todo by now")
        elif args.p:
            res = cur.execute("SELECT * FROM todo WHERE priority==1 AND status==0").fetchall()
            print_tasks(res)
        else:
            res = cur.execute("SELECT * FROM todo WHERE status==0 ORDER BY priority DESC, id ").fetchall()
            print_tasks(res)

    case 'done':
        cur.execute(" UPDATE todo SET status = 1 WHERE id = ?", (args.id,))
        done_title = cur.execute(" SELECT title FROM todo WHERE id = ?", (args.id,)).fetchone()[0]
        print(f"已标记\"{done_title}\"为完成")


con.commit()
con.close()

# https://docs.python.org/zh-cn/3.11/library/argparse.html
# https://docs.python.org/zh-cn/3/library/sqlite3.html
# https://docs.python.org/zh-cn/3.11/library/datetime.html
# https://github.com/hubery258/todo-cli
