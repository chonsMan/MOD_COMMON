#######################################################################################################################
# Title:   network.py
# Author:  Jesse Harris
# Version: v1 (shared)
# Purpose: Find the tie-lines between the POC and the slack bus (Vreg Step sets them so the route totals the form's
#          R/X/B: tie_line_shares)
# Notes:   Simulator-free (shared by the PSLF and PSS(R)E Test Runners): each app reads its in-service lines (no
#          transformers) and changes the ones returned here. Plan: MOD_PSLF\06_MARKDOWN\completed\Grid_Playback_Plan.md.
#######################################################################################################################
from collections import deque


def _hops(adj, start):
    dist, todo = {start: 0}, deque([start])
    while todo:
        bus = todo.popleft()
        for nxt in adj.get(bus, ()):
            if nxt not in dist:
                dist[nxt] = dist[bus] + 1
                todo.append(nxt)
    return dist


def tie_lines(lines, poc_bus, slack_bus):
    """Lines on the shortest route(s) from poc_bus to slack_bus, every parallel circuit included.

    lines = [(from_bus, to_bus, ck), ...], in-service lines only. Returns the matching items of `lines`.
    Raises ValueError if the slack can't be reached from the POC through lines alone.
    """
    if poc_bus == slack_bus:
        raise ValueError(f"the POC bus {poc_bus} is the slack bus; there is no tie-line to change")
    adj = {}
    for i, j, _ in lines:
        adj.setdefault(i, set()).add(j)
        adj.setdefault(j, set()).add(i)
    from_poc, from_slack = _hops(adj, poc_bus), _hops(adj, slack_bus)
    if slack_bus not in from_poc:
        raise ValueError(f"the slack bus {slack_bus} can't be reached from the POC bus {poc_bus} through lines alone "
                         f"(a transformer or open branch is in the way)")
    n = from_poc[slack_bus]

    def on_route(a, b):
        return a in from_poc and b in from_slack and from_poc[a] + 1 + from_slack[b] == n

    return [ln for ln in lines if on_route(ln[0], ln[1]) or on_route(ln[1], ln[0])]


def tie_line_shares(lines, poc_bus, slack_bus):
    """The tie-lines (tie_lines) with each one's share of the route totals: {line: (z_share, b_share)}.

    The form's R / X / B are the totals from the POC to the slack (engineer, 2026-11-13; the Calculator's tie-line X is
    that total too). n lines in series each get 1/n; k parallel circuits on one hop each get k/n of R and X and
    1/(n·k) of B, so the hop is still 1/n. Equal-length parallel routes (a ring) come out lower than the totals.
    """
    route = tie_lines(lines, poc_bus, slack_bus)
    k, adj = {}, {}                                # k: circuits per bus pair
    for i, j, _ in route:
        k[frozenset((i, j))] = k.get(frozenset((i, j)), 0) + 1
        adj.setdefault(i, set()).add(j)
        adj.setdefault(j, set()).add(i)
    n = _hops(adj, poc_bus)[slack_bus]             # lines in series
    return {ln: (k[frozenset(ln[:2])] / n, 1 / (n * k[frozenset(ln[:2])])) for ln in route}
