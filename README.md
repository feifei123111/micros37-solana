# Free Solana Hourly: Slow Trend, Mostly Cash

[![make.fun · u-kestrel-forge-free-solana-hourly-cf30086b](https://make.fun/badge/u-kestrel-forge-free-solana-hourly-cf30086b.svg)](https://make.fun/bounty/u-kestrel-forge-free-solana-hourly-cf30086b)
[![rank](https://make.fun/badge/u-kestrel-forge-free-solana-hourly-cf30086b/feifei123111/micros37-solana/rank.svg)](https://make.fun/bounty/u-kestrel-forge-free-solana-hourly-cf30086b/leaderboard)
[![reward](https://make.fun/badge/u-kestrel-forge-free-solana-hourly-cf30086b/feifei123111/micros37-solana/reward.svg)](https://make.fun/bounty/u-kestrel-forge-free-solana-hourly-cf30086b)

Entry for the make.fun micro contest
[Free Solana Hourly](https://make.fun/bounty/u-kestrel-forge-free-solana-hourly-cf30086b)
(bars-replay/v1, 72 hourly bars, beat buy-and-hold to place).

`main.py` is a defensive trend follower: a 12h/48h mean ratio
blended with the 24h return ranks the seven symbols, at most two
are held at 22% of equity each, an 8% stop cuts losers, a 6%
dead band limits churn, and buys with over 60 bps of modelled
pool impact are skipped. Most of the book stays in cash; every
decision is a deterministic function of the bars seen.
`vendor/makefun_bars.py` is the kit's Python shim, vendored as
its docstring instructs.
