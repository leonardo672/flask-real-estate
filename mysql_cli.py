import subprocess
import os

DB_HOST = os.environ.get("DB_HOST", "127.0.0.1")
DB_PORT = os.environ.get("DB_PORT", "3306")
DB_USER = os.environ.get("DB_USER", "root")
DB_PASS = os.environ.get("DB_PASS", "")
DB_NAME = os.environ.get("DB_NAME", "realestate")
MYSQL_BIN = os.environ.get("MYSQL_BIN", "")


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

    def _find_mysql_bin(self):
        if MYSQL_BIN:
            return MYSQL_BIN
        candidates = [
            r"C:\Program Files\MySQL\MySQL Server 8.0\bin\mysql.exe",
            r"C:\xampp\mysql\bin\mysql.exe",
            r"C:\wamp64\bin\mysql\mysql8.0\bin\mysql.exe",
        ]
        for path in candidates:
            if os.path.exists(path):
                return path
        from shutil import which
        found = which("mysql")
        if found:
            return found
        raise RuntimeError(
            "MySQL client not found. Set MYSQL_BIN env var or install MySQL CLI."
        )

    def _run(self, sql):
        bin_path = self._find_mysql_bin()
        cmd = [bin_path, f"--host={DB_HOST}", f"--port={DB_PORT}",
               f"--user={DB_USER}", f"--database={DB_NAME}", "--batch"]
        if DB_PASS:
            cmd.append(f"--password={DB_PASS}")
        cmd.extend(["-e", sql])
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
            # MySQL batch mode omits trailing tabs for empty columns — pad to match
            while len(vals) < len(headers):
                vals.append(None)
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
