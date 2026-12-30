#!/usr/bin/env python
"""theZoo web dashboard. Run with: streamlit run theZoo_streamlit.py"""

from collections import Counter
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

from imports import globals
from imports.db_handler import DBHandler

REPO_ROOT = Path(__file__).resolve().parent
PAGE_SIZE = 50

BANNER = r"""
 _   _         _____
| |_| |__   __|__  /___   ___
| __| '_ \ / _ \/ // _ \ / _ \
| |_| | | |  __/ /| (_) | (_) |
 \__|_| |_|\___/____\___/ \___/
"""

COLUMNS = ("ID", "LOCATION", "TYPE", "NAME", "VERSION", "AUTHOR", "LANGUAGE",
           "DATE", "ARCHITECTURE", "PLATFORM", "VIP", "COMMENTS", "TAGS")
FILTERS = [("Type", "TYPE"), ("Architecture", "ARCHITECTURE"),
           ("Platform", "PLATFORM"), ("Language", "LANGUAGE")]


@st.cache_data(ttl=60)
def _load_all():
    with DBHandler() as db:
        rows = db.query(f"SELECT {', '.join(COLUMNS)} FROM Malwares ORDER BY ID")
    return [dict(zip(COLUMNS, row)) for row in rows]


def _filtered(rows, search, filters):
    """Rows containing the search text and matching every chosen filter."""
    search = search.strip().lower()
    return [
        row for row in rows
        if (not search or search in " ".join(str(v or "") for v in row.values()).lower())
        and all(row[column] in chosen for column, chosen in filters.items() if chosen)
    ]


def _sample_file(location, suffix):
    """Return the sample's `<name><suffix>` file, or None.

    Falls back to the only file with that suffix, because some folders name
    their files differently from the folder.
    """
    folder = REPO_ROOT / location
    exact = folder / (folder.name + suffix)
    if exact.is_file():
        return exact
    matches = sorted(folder.glob("*" + suffix))
    return matches[0] if len(matches) == 1 else None


def _selected_row(event, page_rows):
    """Return the row picked in a st.dataframe selection event, or None."""
    picked = event.selection.rows
    if picked and picked[0] < len(page_rows):
        return page_rows[picked[0]]
    return None


def _eula_gate():
    """Return True once the EULA is accepted, otherwise show it."""
    marker = Path(globals.vars.eula_file)
    if marker.exists():
        return True

    st.warning(
        "**WARNING:** This program contains live and dangerous malware files.\n\n"
        "It is intended to be used only for malware analysis and research, and "
        "by agreeing to the EULA you agree to use it only for legal purposes "
        "and for studying malware.\n\n"
        "You understand that these files are dangerous and should only be run "
        "on VMs you can control. Running them on a live system will infect "
        "your machine with live and dangerous malware!"
    )
    if st.button("I accept the EULA", type="primary"):
        marker.parent.mkdir(parents=True, exist_ok=True)
        marker.write_text("ACCEPTED")
        st.rerun()
    return False


def _reset_filters():
    st.session_state["search"] = ""
    for _, column in FILTERS:
        st.session_state[column] = []


def _sidebar(rows):
    """Draw the filters and return (search text, {column: chosen values})."""
    with st.sidebar:
        st.header("Filters")
        search = st.text_input("Search", key="search", help="Free text across all fields")
        filters = {}
        for label, column in FILTERS:
            counts = Counter(row[column] for row in rows if row[column])
            filters[column] = st.multiselect(
                label, sorted(counts, key=str.lower), key=column,
                format_func=lambda value, counts=counts: f"{value} ({counts[value]})")
        st.button("Reset all filters", on_click=_reset_filters)
    return search, filters


def _stats(rows):
    types = Counter(row["TYPE"] for row in rows)
    c1, c2, c3 = st.columns(3)
    c1.metric("Total samples", f"{len(rows):,}")
    c2.metric("Unique families", f"{len({row['NAME'] for row in rows}):,}")
    c3.metric("Malware types", len(types))

    chart = alt.Chart(pd.DataFrame(types.items(), columns=["Type", "Count"]))
    bars = chart.mark_bar(color="#00ff41", cornerRadiusEnd=3).encode(
        x=alt.X("Count:Q", title=None),
        y=alt.Y("Type:N", sort="-x", title=None, axis=alt.Axis(labelOverlap=False)),
        tooltip=["Type", "Count"],
    )
    with st.expander("Samples by type"):
        st.altair_chart(bars.properties(height=alt.Step(22)), width="stretch")


def _table(rows):
    """Draw one page of results and return the selected row, or None."""
    if not rows:
        st.info("No samples match your filters.")
        return None

    pages = (len(rows) + PAGE_SIZE - 1) // PAGE_SIZE
    left, right = st.columns([3, 1], vertical_alignment="bottom")
    # Keyed by page count so a narrower filter starts again at page 1
    page = right.number_input(f"Page (of {pages})", 1, pages, key=f"page_{pages}")
    left.caption(f"{len(rows):,} matching. Tick a row to see its details.")
    page_rows = rows[(page - 1) * PAGE_SIZE:page * PAGE_SIZE]

    event = st.dataframe(
        [{"ID": r["ID"], "Name": r["NAME"], "Type": r["TYPE"], "Lang": r["LANGUAGE"],
          "Arch": r["ARCHITECTURE"], "Platform": r["PLATFORM"]} for r in page_rows],
        width="stretch",
        hide_index=True,
        on_select="rerun",
        selection_mode="single-row",
    )
    return _selected_row(event, page_rows)


def _detail(row):
    location = row["LOCATION"]
    st.divider()
    st.header(row["NAME"])
    st.caption(location)

    left, right = st.columns(2)
    for column, fields in [
        (left, [("Type", "TYPE"), ("Version", "VERSION"), ("Author", "AUTHOR"),
                ("Date", "DATE")]),
        (right, [("Language", "LANGUAGE"), ("Architecture", "ARCHITECTURE"),
                 ("Platform", "PLATFORM"), ("Tags", "TAGS")]),
    ]:
        for label, key in fields:
            column.markdown(f"**{label}**")
            column.text(row[key] or "N/A")
    if row["COMMENTS"]:
        st.markdown("**Comments**")
        st.text(row["COMMENTS"])

    st.subheader("Archive")
    sha = ("SHA256", ".sha256") if _sample_file(location, ".sha256") else ("SHA1", ".sha")
    for label, suffix in [("Password", ".pass"), sha, ("MD5", ".md5")]:
        path = _sample_file(location, suffix)
        if path:
            st.caption(label)
            st.code(path.read_text().strip(), language=None)  # has a copy button

    archive = _sample_file(location, ".zip")
    if archive is None:
        st.info(f"No single zip archive found in `{location}`.")
        return
    st.error("**LIVE MALWARE.** Open it only in an isolated, disposable VM.")
    st.download_button("Download sample", archive.read_bytes(), file_name=archive.name,
                       mime="application/zip", type="primary")


def main():
    st.set_page_config(page_title="theZoo", page_icon="🦠", layout="wide")
    st.code(BANNER.strip("\n"), language=None)
    st.caption("Live malware database for analysis and research")

    if not _eula_gate():
        return

    rows = _load_all()
    search, filters = _sidebar(rows)
    _stats(rows)
    selected = _table(_filtered(rows, search, filters))
    if selected is not None:
        _detail(selected)


if __name__ == "__main__":
    main()
