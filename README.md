# Forex Tester History Backtester

## ブラウザでバックテスト

1. 初回はリポジトリ直下で `python -m pip install -e ".[lab]"` を実行します。
2. `python scripts/backtest_lab.py` で [Backtest Lab](http://127.0.0.1:8765/) が開き、初期条件の検証が始まります。終了は Ctrl+C。別の履歴は `--history "D:\ForexTester\data\History"`、ポート変更は `--port 8766` を指定します。
3. 右上の「検証条件」から通貨ペア、時間足、期間、戦略を変更し「バックテスト実行」を押します。取引履歴の行で売買位置を確認し、「取引CSV」で保存できます。画面を更新すると条件と結果は初期化されます。

取引を選ぶと、Entry と Exit の約定価格を破線で結び、保有期間の背景を薄い青で表示します。左右キーで前後の取引に移動します。ドラッグでスクロール、ホイールで拡大縮小、ダブルクリックで選択取引に戻れます。ローソク足は Bid で、買値にはスプレッドが含まれます。ドテンでは前の決済と次の新規注文が同じ位置に重なります。

Forex Tester 6 のローカル履歴を読み取り専用で使用します。対象は USD・EUR・GBP・JPY・CHF・AUD・NZD・CAD 間の保存済みペアで、1回3年・10万本までです。時刻は履歴のまま、損益と初期資金は決済通貨建てです。通貨変更で決済通貨が変わると初期資金も既定値に戻ります。

「分析水平線」をオンにすると、選択取引の判定に使った価格を実線で表示します。よすが式はH1の転換線と転換時の直近12本の高値または安値、Patrick VPは選択した週のVAH（売り）またはVAL（買い）とH4レンジの上限・下限です。線は確定後の表示足から始まり、表示足内に確定と新規約定が重なる場合はその足から描きます。元の価格と確定時刻は取引CSVにも含まれます。

チャート上部の戦略欄で切り替えられます。追加戦略を使う場合は既存環境でも一度 `python -m pip install -e ".[lab]"` を実行して NumPy・Numba を導入してください。

| 戦略 | 判定と費用 |
|---|---|
| [Patrick VP 15分確認（研究）](http://127.0.0.1:8765/?strategy=patrick_quality) | 通常版と同じTP・SLと費用。08:00〜08:15の順行、利確幅が損切り幅の0.5〜1倍、想定費用が損切り幅の10%以下で約定。通常版の件数・勝率・PFと比較可能。[15ペアでの検証結果](docs/quant_organization/experiments/patrick_vp_quality_20261213/report.md)は通算PF0.970で実運用不採用。 |
| [よすが式 H4 / H1](http://127.0.0.1:8765/?strategy=yosuga) | H4方向とH1ダウ転換の方向が一致した場面で戻りを確認。最大90暦日の準備期間。損切り幅はスプレッドの10倍以上。RR1で全決済し、Bid価格差から保存スプレッドを1回控除。 |
| [Patrick VP H4 / 7D](http://127.0.0.1:8765/?strategy=patrick) | 通常方向。直近7日間のH4形と週次VPで判定。保存時刻をUTCと仮定し、JST 08:00判定、08:15約定。2009-10-01以降。スプレッド1 pip、片道滑り0.1 pip、保有日数に応じて1日0.2 pipを反映。 |
| 移動平均クロス・チャネルブレイク | 次足始値約定、期間末終値で全決済、固定スプレッドと設定手数料を反映。固定TP・SL、スワップ、スリッページ、証拠金判定なし。最大DDは各足終値での含み損益と最終決済を含みます。 |

よすが式・Patrick VP は表示時間足によらず1分足で約定を判定します。画面とCSVの時刻は該当する1分足の開始時刻です。選択取引のTP・SLは予定価格です。窓開けや時間決済でExitと異なる場合があります。期間開始時はポジションなしとし、期間末の未決済取引を除外します。固定ロットで費用控除後のpipsを決済通貨に換算し、最大DDも決済ベースで計算します。Patrick研究版の残高連動サイズとは異なります。

独自戦略は [Strategy](src/forextester_backtest/strategies.py) を継承し、確定足ごとに `on_bar` で目標ポジション（買い1・売り-1・手仕舞い0）を返します。[lab.py](src/forextester_backtest/lab.py) の `STRATEGIES` に短期・長期の2引数を受ける生成関数を登録し、[画面](scripts/backtest_lab.html) の選択肢と [rules()](scripts/backtest_lab.js) の説明を追加して再起動します。

索引にはローカル保管・未コミットの研究ファイルも含まれます。`agent_runs/`の結果やCSVはGit管理対象外です。

研究・検証結果・Pineの整理済み入口は[研究総合ガイド](docs/research_index.md)です。
[Pythonスクリプト](scripts/README.md) / [研究結果](docs/research_results.md) / [Pine](scripts/tradingview/CATALOG.md)を目的別に参照できます。

クオンツAI組織の担当・起動方法は
[`docs/quant_organization/charter.md`](docs/quant_organization/charter.md)、
現在の進捗は[`作業台帳`](docs/quant_organization/board.md)を参照してください。

研究・検証・監査を一括実行するエージェントは
[`docs/trading_agents.md`](docs/trading_agents.md) を参照してください。

Forex Tester 6 の `History` ディレクトリを読み取り専用で参照し、バー抽出、
時間足集約、tick 抽出、田向式「4Hダウ＋15分足押し目レンジ」のバックテストを行う
Python ツールです。

## セットアップ

Python 3.11 以上だけで動作します。外部パッケージは不要です。

```powershell
cd C:\Users\minemura\projects\forextester_backtest
python -m pip install -e .
```

インストールせずに使う場合は、コマンドの先頭を
`$env:PYTHONPATH='src'; python -m forextester_backtest` に置き換えてください。

## 基本操作

```powershell
# 参照可能な銘柄とデータ期間
forextester-backtest symbols

# 銘柄情報
forextester-backtest info EURUSD

# 15分足を表示（CSV）
forextester-backtest bars EURUSD --start 2024-01-01 --end 2024-01-07 --timeframe 15m --limit 20

# tickを抽出（巨大ファイルも日時から二分探索するため全件ロードしません）
forextester-backtest ticks EURUSD --start "2024-08-30 20:59:50" --end "2024-08-30 21:00:00" --limit 100

# 田向式 4Hダウ＋15分足押し目レンジをバックテスト
New-Item -ItemType Directory -Force agent_runs/manual_exports | Out-Null
forextester-backtest backtest EURUSD --start 2024-01-01 --end 2024-08-30 --lots 0.1 --trades-output agent_runs/manual_exports/eurusd_trades.csv
```

`--preset auto`（既定）は銘柄名からプリセットを自動選択します。JPYクロス
（`USDJPY`、`EURJPY` など）はUSDJPYの探索値、`EURUSD`だけはEURUSDで独立探索した
研究用設定を使用します。EURUSD設定をGBPUSDへ移した未使用期間テストが4戦全敗
だったため、他のUSDクロスには共有せずPine既定値を使用します。`XAUUSD`、
`BTCUSD`などもFXクロスとして扱いません。

```powershell
python -m forextester_backtest backtest USDJPY --start 2004-01-01 --end 2024-08-30 --lots 0.1 --trades-output agent_runs/manual_exports/usdjpy_trades.csv
```

JPYクロスは「買いのみ・小レンジ1.0 ATR以下・1R全決済」、EURUSD研究設定は
「買いのみ・小レンジ0.75 ATR以下・0.5R全決済」です。
添付Pineと同じ設定へ戻す場合は `--preset pine` を指定します。個別の
`--direction`、`--max-range-atr`、`--target-r`、`--target-fraction` はプリセットより優先されます。

取引回数を増やす研究用設定は `--preset jpy-frequency` です。従来の1時間足・
30分足成績を15分足へ引き継ぐことはできません。15分足は再検証前の研究設定です。

プリセットを明示する場合は `--preset jpy-cross`、`--preset jpy-frequency` または
`--preset eurusd-research` を指定します。旧名称 `--preset usdjpy-70` と
`--preset usd-cross` は互換性のための別名として残しています。

探索条件、期間別成績、過学習上の注意は
[`docs/usdjpy_optimization.md`](docs/usdjpy_optimization.md) を参照してください。
JPYクロスをRR 1:1で再検証した結果は
[`docs/jpy_cross_rr1_optimization.md`](docs/jpy_cross_rr1_optimization.md) を参照してください。
終値ブレイクによるだまし回避の比較結果は
[`docs/false_breakout_filter.md`](docs/false_breakout_filter.md) を参照してください。
4H壁ブレイク後のセオリー形状（ピンバー・包み足）の期待値検証は
[`docs/textbook_retest_shape_expectancy.md`](docs/textbook_retest_shape_expectancy.md) を参照してください。
既知のダブルトップ／ボトム、ヘッドアンドショルダーをネックライン確定で
再計算した結果は[`docs/classic_chart_pattern_expectancy.md`](docs/classic_chart_pattern_expectancy.md)を参照してください。
三角持ち合い、長方形、ウェッジ、フラッグ、トリプルトップ／ボトムの追加検証は
[`docs/additional_chart_pattern_expectancy.md`](docs/additional_chart_pattern_expectancy.md)を参照してください。
これらの形状へ通貨強弱と金・USDトレンドを追加したフィルター検証は
[`docs/intermarket_trend_filter_expectancy.md`](docs/intermarket_trend_filter_expectancy.md)を参照してください。
同じ形状群を5分足へ変更し、市場環境別に再計算した結果は
[`docs/pattern_market_environment_5m.md`](docs/pattern_market_environment_5m.md)を参照してください。
EURUSDの独立探索結果は
[`docs/eurusd_optimization.md`](docs/eurusd_optimization.md) を参照してください。
XAUUSD（金）の探索結果と不採用理由は
[`docs/xauusd_optimization.md`](docs/xauusd_optimization.md) を参照してください。
エントリーを1時間足に固定した代替ロジック3系統の比較結果は
[`docs/alternative_logic_research.md`](docs/alternative_logic_research.md) を参照してください。
56候補のうち学習・検証を通過した候補はなかったため、既定プリセットには
追加していません。
以前の30分足への切替内容と再検証結果は
[`docs/thirty_minute_migration.md`](docs/thirty_minute_migration.md) を参照してください。

TradingViewへ追加できるシグナル表示用Pine Scriptは
[`scripts/tradingview/tamukai_pair_signal_indicator.pine`](scripts/tradingview/tamukai_pair_signal_indicator.pine)、
追加手順は[`scripts/tradingview/README.md`](scripts/tradingview/README.md)にあります。
4H・1Hの加速減速と平行チャネルだけを可視化する場合は
[`scripts/tradingview/yosuga_4h_1h_acceleration_channel.pine`](scripts/tradingview/yosuga_4h_1h_acceleration_channel.pine)を使用します。

`--end` を日付だけで指定した場合は、その日の23:59:59までを含みます。

取引CSVには、別銘柄の実行結果との取り違えを防ぐため `symbol` と `preset` を
各行へ出力します。

既定の履歴場所は `C:\ForexTester6\data\History` です。別の場所は各コマンドの
前に `--history-dir PATH` を指定します。

```powershell
forextester-backtest --history-dir D:\History symbols
```

## バックテストの前提

- 参照元は [`tamukai_1h_pullback_range_strategy.pine`](https://github.com/kazukiminemura/chart_analyser_y/blob/main/scrips/tamukai_1h_pullback_range_strategy.pine) です。
- 確定済み4時間足のダウ構造、21SMA、ATR、確定済みピボットだけで方向を判定します。
- 4時間足ADX/DIは比較用に残していますが、15分足復元版では既定0（無効）です。4時間足のダウ構造とSMA方向は常に必要です。
- 直前3本の15分足から小レンジを作り、押し・戻り、SMA・旧高安値、SL幅、上位足の壁までの余地を検査します。
- 条件成立後にレンジ外へ逆指値を置き、既定8本で失効します。条件成立バー内では約定しません。
- だまし回避のため、既定ではヒゲの突破だけでは約定せず、終値がEntry価格を抜けたことを確認して次足始値で入ります。比較用の旧動作は `--no-false-breakout-filter` で再現できます。
- JPYクロス既定値は構造SLと同距離の1Rで全決済します。
- 開始日より前の履歴も4H構造と指標のウォームアップに使いますが、注文は指定期間内だけです。
- 重要指標カレンダーは取得しません。Pine版の手動停止は `--disable-entries` で全期間に適用できます。
- `Bars.dat` は Bid 価格として扱い、買い約定時に `info.dat` の spread を加算します。
- 同一バー内の価格経路はTradingView同様、始値に近い高値・安値側を先に通るOHLC経路で判定します。tick再生ではありません。
- 最終バーで未決済ポジションを強制決済します。
- 損益は銘柄のクオート通貨基準です。たとえば EURUSD は USD、EURJPY は JPY です。
- 口座通貨への換算、スワップ、スリッページ、証拠金・ロスカットは未実装です。
- `ticks.dat` は参照できますが、現在のバックテスト約定モデルはバー単位です。

Pine版の表示専用の日足・週足ラインと状態テーブルは、売買判定に使われないため移植していません。
また、Pine版の「資産の10%」ではなく、CLIの `--lots` で固定数量を指定します。

主要パラメータはPine版と同じ既定値です。変更可能な全項目は次で確認できます。
バックテストのエントリー時間足は既定で`15m`です。比較用に
`--entry-timeframe 30m`または`--entry-timeframe 1h`も指定できます。
トレンド強度フィルターは既定で無効です。比較する場合は、たとえば
`--htf-adx-length 14 --htf-adx-smoothing 14 --min-htf-adx 20`を指定します。

```powershell
forextester-backtest backtest --help
```

このため、結果は手法の一次検証用です。実運用判断には、口座通貨換算、可変スプレッド、
スリッページ、スワップ、ブローカー固有ルールを追加してください。

## 独自手法を追加する

`Strategy` を継承し、各バーで希望するポジションを `-1`（売り）、`0`（なし）、
`1`（買い）として返します。判定結果はエンジンが次バー始値で執行します。

```python
from forextester_backtest import BacktestEngine, HistoryRepository, Strategy

class MyStrategy(Strategy):
    def on_bar(self, bar):
        return 1 if bar.close > bar.open else -1

history = HistoryRepository(r"C:\ForexTester6\data\History")
engine = BacktestEngine(history.metadata("EURUSD"), lots=0.1)
result = engine.run(history.bars("EURUSD", timeframe="1h"), MyStrategy())
print(result.as_dict())
```

田向式専用エンジンは `TamukaiBacktester`、設定値は `TamukaiConfig` から利用できます。

## ライセンスと出典

田向式戦略モジュールは、MPL-2.0で公開された上記Pine Scriptを基にしています。
原典URLとMPL-2.0表示をコードに残し、パッケージのライセンス表記もMPL-2.0にしています。

## データ形式

実ファイルから次の固定長形式を読み取ります。

- `Bars.dat`: 4 byte 件数 + 48 byte/件（OLE日時、Open、Close、High、Low、Volume）
- `ticks.dat`: 4 byte 件数 + 28 byte/件（OLE日時、Bid、Ask、Volume）
- `info.dat`: `key=value` 形式の銘柄メタ情報

History 配下は一切変更せず、読み取り専用で開きます。

## テスト

```powershell
python -m unittest discover -s tests -v
```
