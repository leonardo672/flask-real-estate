import subprocess
import re
import shlex

MYSQL_BIN = r"C:\Program Files\MySQL\MySQL Server 8.0\bin\mysql.exe"
DB_HOST = "127.0.0.1"
DB_PORT = "3306"
DB_USER = "root"
DB_PASS = "123456"
DB_NAME = "realestate"


class MySQLRow(dict):
    def __init__(self, pairs):
        super().__init__(pairs)
        self._values = [v for _, v in pairs]

    def __getitem__(self, key):
        if isinstance(key, (int, slice)):
            return self._values[key]
        return super().__getitem__(key)

    def __getattr__(self, key):
        try:
            return super().__getitem__(key)
        except KeyError:
            raise AttributeError(key)


class MySQLCursor:
    def __init__(self, conn):
        self.conn = conn
        self._rows = []
        self._index = 0

    def execute(self, sql, params=None):
        if params:
            sql = self._quote_params(sql, params)
        output = self.conn._run(sql)
        rows = self.conn._parse(output)
        self._rows = rows
        self._index = 0
        return self

    def fetchall(self):
        return self._rows

    def fetchone(self):
        if self._index < len(self._rows):
            row = self._rows[self._index]
            self._index += 1
            return row
        return None

    def _quote_params(self, sql, params):
        for p in params:
            if p is None:
                sql = sql.replace('?', 'NULL', 1)
            elif isinstance(p, (int, float)):
                sql = sql.replace('?', str(p), 1)
            else:
                escaped = str(p).replace("'", "\\'").replace('"', '\\"')
                sql = sql.replace('?', f"'{escaped}'", 1)
        return sql


class MySQLConnection:
    def __init__(self):
        self.cursors = []

    def cursor(self):
        c = MySQLCursor(self)
        self.cursors.append(c)
        return c

    def execute(self, sql, params=None):
        return self.cursor().execute(sql, params)

    def commit(self):
        pass

    def close(self):
        pass

    def _run(self, sql):
        cmd = [
            MYSQL_BIN,
            f"-h{DB_HOST}",
            f"-P{DB_PORT}",
            f"-u{DB_USER}",
            f"-p{DB_PASS}",
            f"-D{DB_NAME}",
            "-B",
            "-e", sql,
        ]
        try:
            result = subprocess.run(
                cmd, capture_output=True, text=True, timeout=15
            )
            if result.returncode != 0:
                err = result.stderr.strip()
                if err:
                    raise RuntimeError(f"MySQL error: {err}")
            return result.stdout
        except subprocess.TimeoutExpired:
            raise RuntimeError("MySQL query timed out")

    def _parse(self, output):
        if not output or not output.strip():
            return []
        lines = output.strip().splitlines()
        if len(lines) < 2:
            return []
        headers = self._parse_line(lines[0])
        rows = []
        for line in lines[1:]:
            vals = self._parse_line(line)
            if len(vals) == len(headers):
                pairs = [(h, self._coerce(vals[i])) for i, h in enumerate(headers)]
                rows.append(MySQLRow(pairs))
        return rows

    def _parse_line(self, line):
        return line.split("\t")

    def _coerce(self, val):
        if val is None or val == '' or val == 'NULL':
            return None
        try:
            return int(val)
        except ValueError:
            pass
        try:
            f = float(val)
            if f == int(f):
                return int(f)
            return f
        except ValueError:
            pass
        return val


def connect():
    return MySQLConnection()
