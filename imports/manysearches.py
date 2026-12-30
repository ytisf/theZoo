import re

from imports import globals
from imports import db_handler
from imports.prettytable import PrettyTable
from imports.colors import *

class MuchSearch(object):

    def __init__(self):
        self.db = db_handler.DBHandler()
        self.names = [x.lower() for x in self.db.get_mal_names()]
        self.tags = [x.lower() for x in self.db.get_mal_tags()]

    def find(self, search=(), types=(), languages=(), freestyle=(),
             architectures=(), platforms=()):
        """Rows matching the command-line flags.

        Different flags must all match. Repeated -t or -p give alternatives,
        while every -s term and the -f terms narrow the result further.
        """
        types = {t.lower() for t in types}
        languages = {self._language(p) for p in languages}
        search = [s.lower() for s in search]
        architectures = {a.lower() for a in architectures}
        platforms = {p.lower() for p in platforms}
        allowed = None
        if freestyle:
            self.sort(list(freestyle), show=False)
            allowed = {row[0] for row in self.ar}

        rows = self.db.query(
            "SELECT ID, TYPE, LANGUAGE, ARCHITECTURE, PLATFORM, NAME, "
            "VERSION, AUTHOR, TAGS, LOCATION FROM Malwares ORDER BY ID")
        found = []
        for row in rows:
            if allowed is not None and row[0] not in allowed:
                continue
            if types and row[1].lower() not in types:
                continue
            # LANGUAGE may list several, e.g. "c, cpp"; compare whole entries
            if languages and not languages & {
                    self._language(x) for x in self._entries(row[2])}:
                continue
            if architectures and row[3].lower() not in architectures:
                continue
            if platforms and row[4].lower() not in platforms:
                continue
            text = " ".join(str(v or "") for v in row[5:]).lower()
            if all(term in text for term in search):
                found.append(row[:6])
        return found

    def find_words(self, words):
        """Rows matching the shell's `search` words, by the flags' rules.

        A word naming a type, language, architecture or platform in the
        database filters on that column. Any other word is a text search.
        """
        rows = self.db.query(
            "SELECT TYPE, LANGUAGE, ARCHITECTURE, PLATFORM FROM Malwares")
        known = {
            "types": {r[0].lower() for r in rows},
            "languages": {self._language(x) for r in rows
                          for x in self._entries(r[1])},
            "architectures": {r[2].lower() for r in rows},
            "platforms": {r[3].lower() for r in rows},
        }
        flags = {kind: [] for kind in known}
        flags["search"] = []
        for word in (w.lower() for w in words):
            for kind, values in known.items():
                value = self._language(word) if kind == "languages" else word
                if value in values:
                    flags[kind].append(word)
                    break
            else:
                flags["search"].append(word)
        return self.find(**flags)

    @staticmethod
    def _entries(value):
        return [x for x in re.split(r"[,\s]+", value) if x]

    @staticmethod
    def _language(name):
        name = name.lower()
        return "cpp" if name == "c++" else name

    #:todo: make this more efficient
    def sort(self, args, show=True):
        self.hits = {}
        self.query = None
        self.param = None
        self.prequery = "SELECT ID, TYPE, LANGUAGE, ARCHITECTURE, PLATFORM, NAME FROM MALWARES WHERE "
        self.postquery = " COLLATE NOCASE"
        self.ar = []
        args = [x.lower() for x in args]

        for arg in args:
            for optname, values in globals.vars.opts:
                for value in values:
                    if arg in value:
                        self.hits.update({optname: value})
        # Search by Tag
        for arg in args:
            if arg in self.tags:
                self.hits.update({'tags': arg})
        # Malware name checking has its own iterations to avoid false matches
        if not self.hits:
            for arg in args:
                for name in self.names:
                    if arg in name:
                        self.query = "NAME LIKE ?"
                        self.param = name

        if len(self.hits) > 0:
            self.query, params = self.build_query(self.hits)
            self.ar = self.db.query(self.prequery + self.query + self.postquery, params)
            if show:
                self.print_payloads(self.ar)
        elif self.param is not None:
            self.ar = self.db.query(self.prequery + self.query, [self.param])
            if show:
                self.print_payloads(self.ar)
        elif show:
            print(red("[!]") + " Filter did not match any malware :(\n")

        return self.hits

    # Dynamically build a parameterized SQL where clause.
    # Returns (where_clause_str, params_tuple) so all values are bound
    # via ? placeholders — never interpolated into the SQL string.
    def build_query(self, dic):
        parts = []
        all_params = []
        for key, val in dic.items():
            if isinstance(val, (list, tuple)):
                phs = ','.join(['?'] * len(val))
                parts.append(str(key) + ' IN (' + phs + ')')
                all_params.extend(val)
            else:
                parts.append(str(key) + ' = ?')
                all_params.append(val)
        return " AND ".join(parts), tuple(all_params)

    def print_payloads(self, m, fields=["#", "Type", "Language", "Architecture", "Platform", "Name"]):
        table = PrettyTable(fields)
        table.align = "l"
        for malware in m:
            table.add_row(malware)
        print(table)
        print(bold(green("[+]")) + " Total records found: %s" % len(m) + "\n")
