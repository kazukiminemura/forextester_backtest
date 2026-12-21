2026-12-21 [Gold HICP RR1 Pine](experiments/personal_gold_hicp_20261221/pine.md) 研究用・未採用。OANDA XAUUSD 5分足でチャート更新、1取引の価格表示を確認。

2026-12-20 [Patrick K10 RR65の研究用Pine](experiments/patrick_k10_70_20261220/pine_rr65.md) TV_VERIFIED。TradingViewのOANDAドル円15分足でコンパイル・保存し、10月7日08時15分の買い矢印、Entry・TP・SLと過去の仮想約定一覧の一致を確認。18銘柄・費用2条件のローカル再生は延べ2,030件がPython台帳と一致。実運用は未採用。

2026-12-20 [Patrick K10 朝の勝率約70%](experiments/patrick_k10_70_20261220/report.md) AUDITED_REJECTED。FX8ペアの2017〜2025年、利確幅が損切り幅の65%以下で669件・勝率71.00%・PF 1.015。同じ取引に1 pip上乗せでPF 0.964。学習1,080条件、検証48条件、最終11条件、採用0件。[独立検証](experiments/patrick_k10_70_20261220/validation.md) ・ [監査](experiments/patrick_k10_70_20261220/audit.md)

2026-12-19 [JPY 09:55 SELL 時間決済撤廃](experiments/jpy_no_time_20261219/tick_report.md) 既存3,167件をティックで再計算。9件が日付越え。[1分足検証](experiments/jpy_no_time_20261219/validation.md)も実施。TradingViewでEURJPY 15分足への更新を確認。旧版比較の再現には bb95056 を使用。

2026-12-19 [Pineリファクタリング前後比較](experiments/refactor_parity_20261219/validation.md) 保存FT履歴上の差分0件。JPY埋め込み3,167件、別途M1再生4,556件、K10通常1,626約定・厳しめ637約定。TradingView全履歴の直接比較は未実施。

2026-12-13 [Patrick VP 15分確認版](experiments/patrick_vp_quality_20261213/report.md)。2017〜25年の15ペアで勝率38.42%→55.87%、18,057件→2,547件。3期間で全ペア改善、費用後PF0.970。Backtest Labの研究比較用に追加、実運用不採用。

2026-12-13 [よすが式・Patrick VPの建値決済](experiments/lab_be_20261213/report.md)。2023〜25年15ペアで0.5R・0.75Rとも勝率改善なし。0.5Rでよすが式48.61%→32.24%、Patrick VP37.60%→28.06%。勝率改善目的での追加は見送り。

2026-12-13 [Backtest Lab](../../README.md#ブラウザでバックテスト) によすが式 H4順行・H1戻り RR1、Patrick VP H4_7D 通常版を追加。2025年1月、EURUSD・USDJPYの全5表示足で売買位置と損益を照合。固定ロット・期間内決済のみ。採用判定なし。

2026-12-13 [Backtest Lab](../../README.md#ブラウザでバックテスト) を追加。Forex Tester の保存履歴から2つの参考戦略を実行し、損益と売買位置を表示。3ペア×2期間×2戦略で損益照合済み。戦略採用の判定は対象外。

2026-11-21 FX5通貨でスイープ足の上抜け買い・下抜け売りを検証。2017〜2025年の往復1 pip控除後は15分足28,853件・勝率44.48%・PF 0.426、4時間足2,001件・48.78%・0.800。[方向別成績](experiments/sweep_breakout_m15_h4_20261121/report.md)

2026-11-20 luxalgo_sweeps_m15_20261120。FX5通貨、2017〜2025年の15分足。Only Wicks・Swings 5、翌足始値・ヒゲ先損切り・1R全利確で48,436件。費用前勝率49.76%、往復1 pip控除後46.28%、建値込み47.19%、費用後PF 0.450。独立再生は全取引一致。USDCHFを除く4通貨でも費用後46.24%、PF 0.446。[検証結果](experiments/luxalgo_sweeps_m15_20261120/report.md)

2026-11-18 `patrick_vp_frequency_exits_20261118` **AUDITED_DESCRIPTIVE_NOT_ADOPTED**。FX16通貨で現行のJST08:15エントリーを全件維持。2017〜2025年は通常2,529件・月23.42回、厳しめ939件・月8.69回。半値で50%利確、17時に50%決済、17時損益非正のときのみ50%決済のPF改善は各2/6、4/6、4/6区分。反転時通常量・その他半量では配分後PFが通常1.032→1.061、厳しめ1.117→1.155で6/6。平均サイズは現行比55.4%・55.6%。2026年両費用で改善したが、2010〜2016年の追加比較は両費用で悪化。[比較結果](experiments/patrick_vp_frequency_exits_20261118/report.md) / [検証](experiments/patrick_vp_frequency_exits_20261118/validation.md) / [監査](experiments/patrick_vp_frequency_exits_20261118/audit.md)

2026-11-18 `patrick_vp_reversal_endpoints_20261118` **AUDITED_DESCRIPTIVE_REJECTED**。JST08:15のPatrick VPで、3つの75分区間の始値・終値が実在する場合に「逆行→順行→順行」を判定。FX16通貨、2017〜2025年。通常299件・PF 1.370・合計+32.93R（現行2,529件・1.032・+28.99R）。厳しめ116件・1.583・+14.75R（現行939件・1.117・+30.80R）。PF・平均Rは3期間×2費用で両対照を上回った。勝率と件数を含む事前基準は3/6区分、2026年は通常9件・厳しめ3件。[改善案比較](experiments/patrick_vp_reversal_endpoints_20261118/report.md) / [独立検証](experiments/patrick_vp_reversal_endpoints_20261118/validation.md) / [監査](experiments/patrick_vp_reversal_endpoints_20261118/audit.md)

2026-11-18 `patrick_vp_value_migration_20261118` **AUDITED_DESCRIPTIVE_REJECTED**。同じ現行手法に直近2つの確定週VA中心の移動方向を追加。通常の費用後PFは1.032→1.064、合計Rは+28.99→+24.94。厳しめは1.117→1.273、合計Rは+30.80→+28.52。2017〜2019年は両費用でPFと平均Rが下がり、事前基準4/6区分。[独立検証](experiments/patrick_vp_value_migration_20261118/validation.md) / [監査](experiments/patrick_vp_value_migration_20261118/audit.md)

2026-11-15 `jlaw_vcp_nikkei225_20261115` **AUDITED_NOT_ADOPTED**。日経225の2026-11-13固定構成から2017〜2025年を検証。翌日寄付きまで評価可能209銘柄。厳格版0件、緩和版15件で費用後PFは片道0.10%で2.370、0.25%で2.229。基準669件、PFは1.336・1.253。緩和版は標本数不足で、2023〜2025年の平均Rも基準を下回り採用基準に未達。[検証](experiments/jlaw_vcp_nikkei225_20261115/validation.md) / [監査](experiments/jlaw_vcp_nikkei225_20261115/audit.md)

2026-11-15 `jlaw_vcp_jp_20261115` **AUDITED_NEEDS_EVIDENCE**。日本大型株10銘柄の日足2017〜2025年、VCP厳格・緩和とも約定0件。収縮なしの基準は連続46件、片道0.10%でPF 1.546、0.25%で1.441。VCPの採用は保留。[検証](experiments/jlaw_vcp_jp_20261115/validation.md) / [監査](experiments/jlaw_vcp_jp_20261115/audit.md)

2026-10-19 `gap_fill_m5_20261019` **独立検証完了・ALL_MATCH**：検証担当が研究コードを import しない別実装（`scripts/validate_gap_fill_m5.py`）で保存M1から再計算。比較7,293経路が完全一致・**不一致0**・浮動小数点差9件（相対1e-16）・manifest照合143項目一致（入力SHA256は台帳/研究manifest/検証実測の3者一致、11通貨）。ゲート再判定も同一（母集団PASS 4,443件、全埋め先行**FAIL** 0.5132/0.4397/0.5024、通貨一貫性FAIL 適用読み2/11（final期間のみの読みなら8/11だが期間の事後選択は規約違反）、継続アームPASS）。対照ブロックは検証側が再計算せず（ゲート外）。最終判定 **REJECTED_AT_STAGE_A**（Stage B未実行、コスト後PF・平均netR・集中度は未算出）。研究担当はテスト68件緑、実装バグ3件（`cont_offset`欠落・対照バーの同一分一致が構造的に不能＝±60分帯へ修正・Stage BのR非対称）を修正し、対照修正後もフェード/継続/母集団がJSON等値であることを確認（v1→v2で全ゲート不変）。訂正2件を `docs/gap_fill_m5_20261019.md` §10 に記録（protocol根拠のX=25損益分岐は0.524が正で0.548は2倍コスト値、X=25の全埋め先行は0.2935）。統合報告 `docs/gap_fill_m5_20261019.md`。実注文・外部API・Pine変更・Git公開なし。**仕様欠陥4件**（fill_firstの分母が凍結文に未定義＝決着済み分母なら0.7473で合格する／symbol_consistencyの対象期間が未定義／部分バケットの期間交絡＝比率training14.7%→final63.1%・部分バケットの全埋め率0.6473は完全バケット0.4475より一貫して高い／vs_baselineは鏡像恒等式771=766+5で独立証拠を追加しない）と証拠同一性の不備（v1のコードSHAが現行ファイルと不一致＝現行コードで再生成不可、v1↔v2の差分1,591経路はすべてcontrol.*配下）を `docs/gap_fill_m5_20261019.md` §12 と検証 `validation.md` §7 に記録。判定は適用読み（全事象分母・全期間pooled）による**REJECTED_AT_STAGE_A**であり、独立再現で数値が一致したことを意味する（仮説の一般否定でも収益性の証明でもない）。次の出口契約変更は新規実験IDで事前登録が必要。

2026-10-19 `gap_fill_m5_20261019` Stage A実走・**REJECTED_AT_STAGE_A**：凍結仕様で11通貨・3期間を実行（exit 0、200.5秒、`agent_runs/gap_fill_m5_20261019/stage_a/`）。X=10.0pipsで4,443件（training 2,088/validation 1,047/final 1,308、20件以上の通貨11/11＝母集団ゲート合格）。**全埋め先行率 pooled 0.5132・training 0.4397・validation 0.5024 で事前ゲート（pooled≥0.60、両期間≥0.57）不合格**、≥0.55の通貨はEURCHF/GBPCHFの2つで一貫性ゲートも不合格。継続アーム比は合格（0.4397 vs 0.2141、0.5024 vs 0.1585）。部分回帰は実在（25%埋め93.9%、50%埋め82.4%、48本以内全埋め到達0.5487）だが、RR1全埋め構造はX=10pipsの損益分岐勝率0.560（費用1倍）を**費用前から下回る**。X=25pipsは全埋め0.3064。同一足両到達ambiguous 5件(0.11%)、部分バケット32.6%（副次0.647、ゲート外）、非ギャップ対照は454件のみ一致で弱い。凍結仕様により**Stage Bは未実行**（コスト後PF・平均netR・集中度は未算出、不合格のため仕様上不要）。否定範囲は「週末ギャップが回帰しない」ではなく「RR1全埋め構造が費用障壁を越えない」。独立検証を起動（`validation.md` 進行中）。統合報告 `docs/gap_fill_m5_20261019.md`。次の出口契約変更案は**新規実験IDで事前登録**が必要。実注文・外部API・Pine変更・Git公開なし。

2026-10-19 `gap_fill_m5_20261019` DATA_READY→SPEC_FROZEN：データ担当が11通貨の全件走査（93,919,028 M1→19,002,959 M5、打切りなし、18秒）で台帳完成（`experiments/gap_fill_m5_20261019/data_inventory.md`）。時刻差≥120分のギャップ13,894件（日曜95.5%、持続≥1,440分97.1%）、幅≥10.0pipsは3期間4,389件（1e-9pips許容の規約で4,443件）/≥25.0pipsは3期間1,547件、母集団ゲート（300件・各期間50件・20件以上の通貨6つ）を充足。品質監査は全件で非有限・非正価格・OHLC不整合・重複時刻・順序違反0（負出来高41件・ゼロ出来高20件、出来高は不使用）。Bars.dat SHA256を11通貨分固定し、USDJPY/EURUSD/GBPUSDは fxspace_m5_20261011 の記録と一致。共通期間は2009-10-01〜2026-09-07 23:59（旧台帳の2026-07-17は古い）。責任者が2026-10-19T00:29:28Zに `protocol.json` を凍結（`frozen_at`設定、status=SPEC_FROZEN）。凍結前スモークで実装バグ（`cont_offset`欠落）を検出し修正済み。未確認: 時刻基準、真のholdoutなし、tick内容、負出来高のin-scope件数キー欠如。次: 研究実装の境界テスト緑化→Stage A実行→独立検証。

2026-10-19 `gap_fill_m5_20261019`開始：ユーザーが本格研究の再開を選択（モデルは指定によりdeepseek-v4.1-flash、AGENTS.mdのgpt-6-astra固定からの逸脱として記録）。事前証拠スカウトが候補3件（ギャップ全埋め/月末フロー/共通因子残差）を比較し、責任者が候補A「週末・休場ギャップの全埋め先行率」を採用。理由は損益計算前のStage Aで棄却可能、時刻基準未確定の制約に抵触しない、費用/R構造が反復失敗様式F1（費用でエッジ消滅）とF3（費用/初期リスク過大）と逆向き。仕様: M5時刻差≥120分の最初のバー、フェード方向、約定=ギャップバー始値（spread＋滑り0.1pip）、ストップ=ギャップ幅、ターゲット=直前終値（構造的RR1.0）、最大48本、同一足両到達はストップ優先＋ambiguous。閾値X=10.0pips主/25.0pips副の2固定・探索なし（X=5pipsは損益分岐勝率0.62で過大なため不採用。X=10で0.56、X=25で0.548）。期間2009-10-01〜2016-12-31/2017-01-01〜2021-12-31/2022-01-01〜末尾、コスト1倍/2倍。Stage A→Bの事前ゲートは `experiments/gap_fill_m5_20261019/protocol.json` に固定（凍結前ドラフト）。先発: 主=計画/凍結/統合、data=台帳とギャップ母集団、research=Stage A実装、validator=独立再現（data完了後に段階起動）。実注文・外部API・Pine変更・Git公開なし。環境は `docs/quant_organization/local_environment.md`（DSH sandboxでのPYTHONPATH方式）。実測: 11通貨すべてのM1 bar_endは2026-09-07 23:59で共通、pip定義も全通貨妥当、pnl通貨はUSD/JPY/CHFに分かれる。次候補（未着手・採用判断なし、スカウト提案の保留分）: B=月替わりフロー（turn-of-month）日足ドリフト、C=クロスペア共通因子の残余リバージョン。Cは期間・通貨横断とパラメータ選択が増えるため、A/Bの結果を確認してから増分比較として扱う。

2026-10-16 `ytt_jev_monitor_20261016`：ユーザーが5分ごと撮影/Jev候補通知アプリを依頼。固定3円維持を明示回答、残4回。主=サーバー排他/300秒制限/費用表示/実機、UI担当=共有/5分timer/通知/停止、監査担当=ライフサイクル・HTTP独立テスト。実機でwindow共有をtab限定が拒否したため、window可＋送信前プレビュー確認へ変更。課金追加前、収益性未検証・注文なし。docs/ytt_jev_monitor_20261016.md。

2026-10-16 `ytt_jev_vision_20261016`接続確認完了：YTT/USDJPY5分を撮影→画像API1call→hold（最新成立/上位足根拠不足）。input4053tokens、予約0.5505024円/固定3円。37tests成功、UI実表示と保存/再読込を確認。試作判断補助のみ、画像意味精度/収益性未検証・売買戦略採用なし。

2026-10-16 `ytt_jev_vision_20261016`：ユーザー再依頼によりYTTスクショ→Jev買い/売り/様子見の手動試作。主=loopback UI/実機接続/統合、research=画像APIと固定3円予算/21tests、audit=独立セキュリティと時刻/予算検証。旧停止済み1.13研究を再開せず固定1.14画像APIへ単発接続。画像判断は試作・AI確率≠勝率・注文なし。統合 docs/ytt_jev_vision_20261016.md。

# クオンツAI組織 作業台帳

## 現在の目的

2026-10-16 `bari_video_20261016`最終：AUDITED_REJECTED_DESCRIPTIVE_PROXY。独立ALL_MATCH、独自会計/統合報告/全事前gate一致、最終19tests成功、重大未解消不一致なし。不採用研究として引渡し可、原法の裁量全体や公称勝率の直接検証・実運用採用ではない。詳細 `docs/bari_video_20261016.md`、最終監査 `experiments/bari_video_20261016/audit.md`。費用前の小さな利益が仮定費用で消え、主RR1は全3区分赤字、RR1.5/2も全区分合計赤字。元データ・仕様・結果は保存、既存Pine変更・注文・外部API・Git公開なし。

2026-10-16 `bari_video_20261016`研究・独立検証完了：研究exit0、独立exit0 ALL_MATCH。入力M5 1,365,021行、全162Rcases+12USDJPY口座/延べ32,697取引観測/9prefix/OPENS0/gates一致。主EMA RR1通常2020–22=369件/49.59%/PF0.8796、23–24=238/45.80%/.6691、2025=127/50.39%/.8501。3区分合計734/48.50%/PF.8006/平均−.0800R、費用前PF1.1298→費用2倍.5636。主全期不合格。RR1.5/2の全区分通常PF.8280/.8494、後選抜なし。USDJPY主通常100万→900036円（−99964、halted=falseでも最小数量不足28回）、未停止を安全性としない。独自会計監査一致、最終統合報告監査待ち。原法裁量/三角未再現・既閲覧を保持。統合 `docs/bari_video_20261016.md`。

2026-10-16 `bari_video_20261016`仕様凍結・実走開始：source本人動画23:20とCanva照合済み、EMA部分のみ機械近似。19tests成功、validator/audit事前criticalなし。2026-10-15T23:59:44.438278Zにprotocolと14入力実装SHAを固定。H1方向/EMA→M15転換→後続M5転換→EMA25順逆順（M5転換同足の真cross可）、M15pivot代理SL、RR1主・1.5/2参考、direct対照。2020–22/23–24/25全固定記述、3通貨×2arm×3RR×3費用=162cases＋12連続USDJPY口座。末端OPEN_MARK分離、entry足未来complete排除、floor/gap/費用一回を事前検査。原法公称勝率の再現とは呼ばず、三角は未検証。結果・独立全再生・最終監査は未完了。

2026-10-16 `bari_video_20261016`開始：ユーザー指定動画 https://www.youtube.com/watch?v=jbl2DALIEWw のバリ式を検証。主=計画・仕様凍結・統合、source研究担当=指定動画の一次資料・時刻付きルール、data担当=保存済み履歴の品質・利用可否。独立検証・監査は仕様と入力確定後に段階起動。現状 SOURCE_REVIEW / 実走未開始。動画と無関係の同名手法で代替せず、曖昧部分は仮定として分離する。実注文・有料API・Git公開・既存Pine置換なし。

2026-10-11 `fxspace_m5_20261011`最終: AUDITED_REJECTED_DESCRIPTIVE。独立検証・監査・統合報告の数値/状態一致、重大未解消不一致なし。M5頻度増は確認、収益候補4中0、不採用研究として引渡し可、採用不可。最終監査 `docs/quant_organization/experiments/fxspace_m5_20261011/final_audit.md`、統合 `docs/fxspace_m5_20261011.md`。

2026-10-11 `fxspace_m5_20261011`独立確認完了: ALL_MATCH exit0。M5 692,393行/27,901signal/64CSV5,926重複観測/456,945項目/9prefix/16円口座全曲線と全gate一致、主4全不通過選抜0。独立validatorのみ月次cutoff hoist/NPZ一括読込を等価最適化し、64月次ケース/30配列一致を記録。未完了attempt2件保持、研究条件/結果/旧依存不変。監査独自3,594,640円曲線点等一致、最終引渡し監査の確定待ち。

2026-10-11 `fxspace_m5_20261011`学習完了: exit0、主4全不通過、選抜0後期なし。旧9/6件→M15一致RR1.5=31/PF_R1.1114・RR2=14/.6464、M5単独=224/.6540・105/.4847。M5単独RR1.5は24.89倍・各通貨67/70/87で件数gate達成も全通貨赤字、費用2倍PF.5115。USDJPY通常100万→906,020円(−93,980円)、stress停止。22tests成功、正式freeze12:02:04.193027Z、結果後変更なし。独立全信号/64CSV/16口座検証・最終監査中。統合 `docs/fxspace_m5_20261011.md`。

2026-10-11 `fxspace_m5_20261011`開始: ユーザーM5トレード/取引数増の依頼。旧entryは既にM5のためシナリオ判断をM5へ変更。H1一致を外しM15方向一致/M5単独×最低RR1.5/2の主案4+直接対照4限定。旧9/6取引より増加＋合計200各50/PF1.15/費用2倍/集中/円停止/対照比の事前基準。原cache読取再利用、結果前仕様レビュー/テスト/freeze、2020–22から最大1選抜、失敗で後期なし。主=統合、research=新仕様/実装、data=SHA/品質、validator=独立再現、監査はdata完了後の段階起動。旧研究/価格表示保持。計画 `docs/fxspace_m5_20261011.md`。

2026-10-11 `fxspace_proxy_20261011`最終: AUDITED_REJECTED_DESCRIPTIVE。最終監査は統合報告/台帳/独立検証/resultsの数値・状態・限定を照合、重大未解消不一致なし。不採用研究として引渡し可、戦略採用不可。最終監査 `docs/quant_organization/experiments/fxspace_proxy_20261011/final_audit.md`。

2026-10-11 `fxspace_proxy_20261011`学習・独立検証完了: REJECTED_AT_PHASE_SCREEN、選抜0。押し戻り候補最低RR1.5は9取引/勝率55.56%/PF_R1.145/費用2倍.915、最低RR2は6取引/33.33%/.605/.489。取引数・費用耐性等の事前基準未達、後期未実行。11:03:48Z正式freeze、13tests成功、研究exit0、結果後条件変更なし。独立M5 692,393行/729signal/32CSV288重複含む取引観測/109,824項目/9prefix/241合成ケースALL_MATCH exit0。監査独自8口座1,797,320曲線点等一致、最終監査文書はfinal_audit.md。公式裁量全体の否定と区別し、月利5%の証明なし。統合報告 `docs/fxspace_proxy_20261011.md`。

2026-10-11 `fxspace_proxy_20261011`開始: ユーザー指定 https://fx-space.com/intro/ の公式公開講座/操作説明を調査、ライン/ナウキャスト/シナリオの公開自動字幕3本を取得。ユーザーは裁量部分の数値近似backtestを選択。旧D/W+M15突破とは別で、H1環境→M15の事前TP/SL→M5転換→初回押し戻り/再開→崩壊取消を近似。最低許容RR1.5/2を次ライン固定TPで確認、2候補+2対照限定、仕様freeze前。dataは原6,788,346M1→1,365,021M5生成/全455,174旧M15再集約一致。元時計/price side/既閲覧/公式裁量の数値化仮定は制約として保持。主=計画/報告、research=source/近似仕様実装、data=新M5cache、validator=旧公式差分/新独立再生。API/注文/Pine変更/公開なし。`docs/fxspace_proxy_20261011.md`。

2026-10-11 `new_logic_20261011`最終: AUDITED_REJECTED_DESCRIPTIVE。validation/audit文書完成、5固定SHA/実行順/全会計照合一致。不採用研究記録として引渡し可、採用6候補中0。RR1.5の2件黒字を証拠不足として保存、月利5%や安全性の実証なし。

2026-10-11 `new_logic_20261011`学習終了: exit0/11tests。全6候補が件数/分散基準不足、選抜0・後期未実行。圧縮リテスト各2取引/PF_R RR1/1.5/2=.838/1.299/0、失敗突破各15取引/.775/.427/.570。A1.5黒字2件は証拠不足、他5も観測赤字の極小標本。この固定実装を不採用とし、価格構造一般の否定とは区別。独立96CSV/444取引観測/9prefix/16,909,672配列値/47,585項目・全gate一致exit0。監査独自24口座/1,797,744equity点/864月セル一致。条件緩和・再探索・Pine変更・API・注文なし。報告 `docs/new_logic_20261011.md`。

2026-10-11 `new_logic_20261011`: 旧低実現RR/期待値方式を候補から除外し新案研究、旧証拠保持。主=計画/固定条件/台帳、data=原M1/保存M15照合、research=2価格箱仮説+対応対照、validator=独立因果/約定/会計。ユーザー明示回答により全決済RR1/1.5/2の6候補+6対照固定、train最大1選抜・検証落ちで繰上げなし。3通貨M15 455,174本/原M1 6,788,346本全一致、source時計/price side/実費用制約・既閲覧期間を継承。資金100万円/90万円停止はUSDJPY数量口座で診断、他通貨R値を円合算しない。実運用採用・Pine置換・JevAPI・注文・Git公開なし。統合計画 `docs/new_logic_20261011.md`。

2026-10-10 YTT過去Entry表示: 小さな表示修正。unifiedと再生成builderのみ更新、成立次の連続chart足始値を方向/価格付きreference labelとして保存。simple独立、既定50/設定10–100、欠損/休場次足は抑止、実注文履歴と区別。19関連静的tests、USDCHF15mで買いEntry0.83079/0.83151実表示、旧instance除去・レイアウト保存・viewport復元。通知/売買条件変更なし、採用主張なし。証拠 `artifacts/ytt_entry_history_20261010/verification.json` と `chart.png`。

2026-10-10 ロジック比較動画: ユーザーのJev保留・YTT順張り/BB3σ反転の視覚比較依頼。主=保存履歴のMP4作成、audit=元帳/価格/時刻照合。USDJPYで両方式にentryのある最初の3日(2023-01-13/01-23/02-01)、上下共通M5チャート/価格軸、YTT判断M15/DW・BB判断M5、Entry/SL/TP/決済を字幕表示。原CSV/AIなしoriginal JSON保持、戦略変更/APIなし。BBのexit足開始時刻は非gap+300秒の確定後に表示する修正済み。H264 1600x1000/12fps/1671frames/139.25秒、5位置decode成功。元帳件数YTT2/3/6・BB1/1/1とM15集約88/94/90本一致。費用差1.6/1.0pips、source時計未確定、研究診断の比較で円口座実績/採用証拠ではない。成果物 `artifacts/logic_comparison_20261010/ytt_vs_bb3_usdjpy.mp4`、`manifest.json`。最終固定監査PASS_FOR_DESCRIPTIVE_VIDEO、`verification.json`保存。全1671frame decode、BB3章表示時刻境界・実encoded4frameとsource一致、source/manifest/mp4/preview SHA固定。

2026-10-10 YTT×Jev API改善研究: 主=計画/予算/実API実行/報告、data=保存入力と旧応答台帳、research=新Python bridgeと境界tests、validator=独立会計/causality、audit=費用/採用証拠照合。ユーザー相場過去データ送信と100円上限承認、引当90円。モデルjev-1.13.0固定、旧BB M5応答をYTT M15/DWへ流用しない。同待機AIなし対照とRR1/1.5/2を事前固定、既閲覧2020–2025で真holdoutなし。現在NEEDS_EVIDENCE / PARTIAL_API_STOP。実API1887件、有効1884件/6659(28.29%)、累計3無効で事前ルール停止exit0。管理換算23.8829052円(有効22.231398+無効予約1.6515072)、100円以内。部分評価Jev通常PF RR1/1.5/2=0.813/0.797/0.797、全合算赤字。後期API送信/採用なし。統合`docs/ytt_jev_20261010.md`、最終独立検証・監査完了。1887payload/応答/台帳・60CSV/37490重複含む取引観測の再計算一致、凍結11SHA一致。独立円曲線/CI未完了、部分診断の引渡し可・戦略採用不可。Pine任意HTTP不可のためPythonで連携し、未採用条件を価格表示へ混入しない。証拠 `experiments/ytt_jev_20261010/`。

2026-10-09 18銘柄の1本化: unified Pineに全18/A9/B9選択と64request対応チェックを追加。全18は最大63件でBasic40件上限では同時監視不可。既定A9で9/18表示、全18＋非対応ならデータ取得せず理由表示。条件変更や交互スキャンによる見逃しは導入しない。元A/BはBasicの全18同時監視用として保持。54tests成功、全18の64件プラン実走は未検証。

2026-10-09 画像18銘柄監視: 既存utilityの銘柄/表示拡張。Basic2本/request40上限に合わせA価格＋9銘柄(max36)、B9銘柄(27)を実装。53tests、A個人版3/B版2本文一致/実コンパイル・両表示、初版RE10127修正。22:15AUDNZD買い候補1.24393、6銘柄突破待ちを実確認。状態TV_VERIFIED_LIMITED_UTILITY、詳細 `experiments/ytt_watchlist_20261009/verification.md`、導入 `docs/yosuga_ytt_watchlist.md`。通知作成/実受信は未実施、旧ファイル保存、注文/収益採用なし。

2026-10-09 YTTシンプル表示: ユーザーのタイミング見逃し低減依頼に表示だけ対応。既定simpleON、詳細MTFと過去イベントラベルを非表示、通貨/タイミング/価格の3列で新規成立→未消費待ちを優先。古い/欠損は更新待ち。既存確定条件と通知gate維持、51tests、個人版8本文一致/SHA4A32...F8E3/実更新。実通知受信・新規市場成立は未確認。利用者が通知対象ON＋Any alert() function callのアラートを作成する。詳細 `experiments/ytt_status_layout_20261009/verification.md`。

2026-10-09 追加UI修正: ユーザー画像の右側突破候補tableを省略、枠/背景も透明化。上位足table/通貨一覧/価格描画と任意BB集計を保持。50checks、個人版6本文LF一致/SHA DC8809...24C7、EURJPY15m実表示確認。詳細 `experiments/ytt_status_layout_20261009/verification.md`。

2026-10-09 YTTステータス配置: 全tableを専用下段paneの左=上位足、中央=8通貨、右=現在候補＋任意BB集計へ集約。価格描画はメインchart保持。主担当の小さな表示修正、元ソース/売買計算保持。50checks成功、個人保存版4本文LF一致、GBPJPY5m・1280×900でYTT/BB一覧と集計ON/OFFを実確認。SHA3FB0...CFEDC。証拠 `experiments/ytt_status_layout_20261009/verification.md`。旧版を外し追加し直してpane配置を復元、高さ不足時は境界を上へドラッグ。

2026-10-09 YTT＋BB3σ反転: 既存BB反転core/仮想RR1/scannerを名前空間化して合成。元3ソース保持、YTTとの売買ANDなし。共有8通貨YTT/BB一覧選択、BB価格plot/labels force_overlay、勝率右上既定OFF、5分限定OFF(現在足判定)。Pine担当generator/combined、独立validatorBB5区間逆変換一致・35tests、主50tests/個人版3本文LF一致/実コンパイル・EURUSD15m両一覧とBB/YTT水平線、5m版2勝率配置確認。最終SHA767B...4163D。証拠 `experiments/ytt_bb_combined_20261009/verification.md`。収益未検証/通知実受信未確認。

2026-10-09 YTT統合表示: ユーザー画像はFX候補一覧のみで分析補助がなくライン消失。既存2本を合成した `yosuga_ytt_combined.pine` を1本で導入できるよう作成。価格描画/状態table force_overlay=true、FX一覧は別pane。元2ソース/条件は保持、ピボット入力共通化、手動点選択confirmはOFF。16checks成功、個人版1本文LF一致/SHAED27...4F44、EURUSD15m高安＋8通貨、USDJPY1hチャネル実機確認。現在EURUSDのチャネル条件不足は維持。詳細 `docs/yosuga_ytt_combined.md`。収益採用なし。

2026-10-09 FX候補一覧: TV_VERIFIED_LIMITED_UTILITY。専用Pine8通貨、既定15分/DW、候補成立/待ち/突破済/方向/価格/時刻/鮮度、別pane。Pine担当実装・独立validator18境界読取検算・主実機コンパイル/全文改行正規化一致/8通貨描画確認、15構造tests成功。SHA7095369e...250f8cd個人版2。条件変更や利益採用なし。既存assistant857A維持。実通知受信は未確認。証拠 `experiments/ytt_fx_scanner_20261009/verification.md`。

2026-10-09 ytt_monthly5_fx_20261009最終：AUDITED_REJECTED_DESCRIPTIVE。新2候補D/W M15/H1＋H1比較3cases、freeze6+refs3SHA、26tests成功・研究exit0。全6USDJPY継続口座100万→90万停止、5%0/72月。通常A229取引/PF_JPY0.7516、B699/.8898、C1310/.9387。B最良月3.7941%、後期赤字。独立原M1から6,788,346行/9prefix/40,442観測/1,728月/898,128円曲線/全gate一致exit0、監査独自円2,994/R37,448等再計算一致。report/validation/audit完成、不採用記録として引渡し可、利益戦略の月利5%目標は未達。結果後再探索・Pine売買移植・実注文なし。

2026-10-09 ytt_monthly5_fx_20261009開始：ユーザー月利5%へ目標変更、対象FX確認、元金100万円/元金損失10万円停止を維持。旧H1/H4M15不採用を保持。D/W M15、D/W H1、H1 noHTF固定3caseの仕様作成中。主=data/研究/独立検証に分担、plan/data_inventory保存、結果前ゲートを指定。真holdoutなし・利益保証/ロット増/実注文なし。freeze前の実走は禁止。

2026-10-09 日足状態対応：日足では週足＋月足を自動使用（既定ON）、左下月足行追加。指定時間足/strict上位ガードを維持し、不足高安は候補抑制・データ不足表示。Pine担当=source、主=tests/docs/TV、validator=読取。最終個人版13/SHA857A...0F1AD本文一致、SMR日足W/M下降の成立7.61、15分D/W売り待ち7.23、日足OFF設定不正→ON復帰を実機確認。構造12tests成功、daily_status_plan/verification/validationに記録。収益性未検証。

2026-10-09 SMR日足描画修正：旧版10の高安・チャネル縦線をSMR1Dで再現。Pine担当が自動描画をbar_index+1/+2へ修正、価格・候補条件維持。個人保存版11・SHA716889...3CEFD本文一致、水平高安・平行チャネル・移動/価格軸変更を実機確認、構造11tests成功。将来チャネル傾きは標準時間幅/バーの近似。daily_render_plan/verification/validationに記録。候補既定1D/1Wは日足では設定不正ガードが作動する。研究採用・実注文なし。

2026-10-09 週足追加：ユーザーが「週足を上位足の一致条件に使う」を選択。YTT候補既定を日足1D＋週足1Wへ変更し、左下W行も追加。Pine担当=source、主=tests/guide/実UI、独立validator=読取確認。個人保存版10・SHA D3C535...57E84のUI全文一致、GBPUSD15でD/W下降/H1H4上昇でも売り待ち1.32312を視認。構造10tests通過、限定分析補助の独立確認完了。weekly_verification/weekly_validationを保存。D/W条件の収益性・全遷移・週跨ぎUIは未検証。旧H1/H4研究の不採用と区別し、実注文・Git公開なし。

2026-10-09 `ytt_profit_feasibility_20261009`：月利益300万円目標、元金100万円・元金損失10万円停止で固定2条件のH1/H4合意M15突破研究。原M1先頭欠損の時刻不備を修正して同条件再走exit0、初回135成果物は無効保存。後期2023–24 2,973件/PF_R0.6803/−439.5425R、2025 1,499件/0.7353/−181.7686R、各3通貨全赤字。USDJPY通常費用継続口座74取引で2020-02-14 source18:30資産90万円停止、月300万円0/72月。独立別実装で原6,788,346M1・54,908候補・9prefix・52明細65,999観測・円曲線/月別・全ゲート一致、監査も独自会計一致。最終AUDITED_REJECTED_DESCRIPTIVE。不採用証拠は引渡し可、利益戦略の目標は未達。2020–25既閲覧/時計価格側不明/スワップ未算入を継承。後続D/W補助変更の成績には流用しない。実口座・保証・ロット増・利益戦略採用・外部API・Git公開なし。

2026-10-09 YTT突破候補追加：ユーザーが「どの価格を突破すればトレードチャンスか」を優先し、上位足一致時だけ表示する案を選択。H1/H4一致（独自補助条件）＋現足の確定高安終値突破を価格付きで表示。使用済ピボットの再追随を抑制。主=仕様・tests・実UI、Pine=実装/guide、独立validator=45境界検算、audit=証拠確認。最終SHA0726D293...6D06、個人保存版7のUI全文一致、構造pytest9成功。USDJPY売り157.751、EURUSD確認設定で買い1.12180、不一致/時間足不正/操作後価格一致を視認。記録はchance_plan/chance_validation/chance_verification/chance_audit。限定分析補助、収益性合格/公式完全再現/実注文/公開/Git pushなし。

2026-10-09 YTT補助最終監査：`yosuga_ytt_assistant_20261009/audit.md` の証拠照合と監査側pytest5件成功により `AUDITED_DELIVERABLE_LIMITED_UTILITY`。限定分析補助として引渡し可。TradingView操作は主が実施、監査は保存証拠を確認。公式再現・収益性合格・実運用承認は含めない。

2026-10-09 `yosuga_ytt_assistant_20261009`：ユーザー指定「TradingView」に対する分析補助indicatorを実装。主=計画・統合・実UI検証、Pine担当=新規Pineとガイド、独立検証=読取レビュー、品質監査=証拠確認。公式YTT内部仕様は未取得のため公開機能の近似と明記。売買戦略の採用工程ではなく、確定高安/チャネル/MTFと手動シナリオ・理論数量のutility。計画・独立所見・実機証拠 `experiments/yosuga_ytt_assistant_20261009/`。状態：IMPLEMENTED_UTILITY / TV_VERIFIED_LIMITED_UTILITY。pytest5成功、最終Pine SHA AF207F...3079を実コンパイル・個人スクリプト保存・保存版3のUI読み戻しSHA一致。EURUSD15分/1時間、買い/売りRR1/数量1、逆SL/係数0/最小数量未満/M15下位除外を確認。実機で表示重なり・保持線縮尺・方向による減算誤差を修正、独立レビューで微小slope比較を修正。最終5画像と確認範囲はverification.md。アラート実受信/他銘柄/全遷移は未確認。既存戦略の不採用結果は保持、実注文・有料API・公開・Git pushなし。

2026-10-07 `btc_bb_allhours_20261007`：ユーザーがFX夜間時計の証拠待ちから、BTCの時間帯制限なし検証へ切替を依頼。主担当=結果前計画/台帳/統合報告、data担当=既存BTC M1cache SHAと利用可能性、研究担当=専用M5runner/tests/仕様/結果、独立担当=事前仕様確認と別実装validation、品質監査は後続工程。実注文ではなく保存履歴バックテスト。
状態：SPEC_DRAFT / DATA_READY_WITH_LIMITATIONS。ユーザー回答で「CFDなど・買いと売り」「GMOコイン・暗号資産FX」が確定、暫定現物long onlyを結果前に撤回。BB反転を比較対象にレンジBBと確定H1順行M5中央線回復の固定2候補、全曜日/全時間・両方向・全決済RR1。FXの3pipや旧BTCcost/risk0.15、現物cash会計を暗黙流用せず、qtyBTC/CFD損益/1x notional cap/費用を計算。既存BTC2020–2026-10-06 M1cacheを優先、完全5M1のM5と完了H1、sourcecalendarの日別頻度を使いJSTとは呼ばない。時間帯制限なしなので時計不明は入場研究のblockではないがGMOのJST6時課金は再現不可。GMO公式の注文fee0・持越0.04%/dayを参考に、metadata spread60.643USD/slip0.01%と増加費用spread90.9645/slip0.02%、時計不要の保守funding proxyを結果前に仕様化する。保存BTCUSDはGMO BTCJPYの実feed/実spread/過去料金の証拠ではなく、採用承認false。3方式×3期間×通常/増加費用/費用なし参考=27casesを結果前に固定し、仕様・独立確認・tests後に凍結実走。過去研究/原履歴/Pine保持、有料AI/API・実注文・Git公開なし。

BTC事前確認：主の実装読取、関連41tests（新規16）、独立事前review、品質事前監査PASS。非有限/非正資産・risk/qtyの拒否、負資産保持、hypothesis/data_inventoryの凍結対象追加を結果前に修正。結果後の条件変更なし。主は仕様・入力・source SHA凍結後の固定27case実走と独立別実装再計算を承認。
BTC最終進捗：VERIFIED_DESCRIPTIVE_CFD_PROXY / AUDITED_REJECTED_DESCRIPTIVE_CFD_PROXY。研究session15483・独立14585ともexit0、27cases/64,138延べ決済/88,359判断/30,149,757MTM/22,239日別/63年別/9prefix/9SHA/全gate一致。監査別式も全27case会計/価格RR/qtycap/funding/PF/勝率/DD一致exit0。通常BB完全日平均1.60/1.98/2.16、勝率19.58/15.86/20.29%、PF0.185/0.150/0.266。range約1/day、trend8–10/day、全通常/増加費用・全期間赤字。事前coverage基準も不通過。即時spread超SLの12,720延べ観測と微小fractionqty継続を制約として保存。GMO BTCJPY/feed実spread/最小qty/証拠金/実6時料金/未使用期間未再現、actualGMO=false/adopt=false。統合`docs/btc_bb_allhours_20261007.md`、結果後再探索/Pine変更/API/注文/Git公開なし。旧FX時計goalのblocked状態は変更しない。

2026-10-07 `bb_night_rr1_20261007`：継続goal「Forex Testerのデータでロジックを吟味」を、夜合計2〜3回の利用条件に沿う限定研究として開始。主担当=条件承認/台帳/統合報告、data担当=cache SHA/時計証拠、研究担当=専用runner/tests/仕様/結果、独立担当=仕様事前確認/別実装validation、監査は後続工程。旧ファイルは保持。
状態：SPEC_DRAFT / CLOCK_NEEDS_EVIDENCE。夜窓は返信未受領のため19–24JSTを暫定設計値とし、GMT0主仮定/GMT+2/+3/+9固定感度とallhoursを区別して全報告する。仮定から好成績の時差を選ばず、実時差/DSTと時間帯確認前に採用しない。候補はレンジBB反転とH1順行M5中央線回復の2方式、baselineは既不採用反転方式。RR1、通常1pip/stress1.2pip、2020–22/2023–24/2025既閲覧。日別件数・ゼロ夜・同時機会・夜外保有と費用後採算を併せて確認する。結果前仕様凍結・独立確認後のみ実走。有料Jev/API、Pine変更、実注文、Git公開なし。
進捗：SPEC_FROZEN / RUNNING_CONDITIONAL_CLOCK。独立検証・品質監査の事前確認、主承認、10境界tests後に凍結し、研究実走session31596を開始。main関連46tests成功。入力21SHA一致・保存M5全3,182,106本のOHLC/時刻基本検査異常0。主計画に結果前追加したcoverage条件はM5完全夜100以上/全weekdayの80%以上。固定3方式×7通貨×3期間×5時間条件×2費用=630cases。監査は既存Astra子担当へ役割指示を渡した運用で自動設定読込の証明ではない。結果・独立再計算・最終監査は未完了。
最終進捗：VERIFIED_REJECTED_CONDITIONAL_CLOCK / AUDITED_REJECTED_DESCRIPTIVE_CONDITIONAL_CLOCK。全630実走session31596と独立session26593がexit0。158,823候補/348,864決済観測+34open/94,170,708MTM/21prefix/15coverage/46,980夜台帳/90合算/1,260年別セル/全gate一致。主GMT0の比較BB平均2.66/2.47/2.48夜約定、PF_R0.698/0.679/0.719。レンジBBは約1.5件、H1順行は約10件で双方赤字。学習・検証は全方式で費用前も赤字。2候補全固定clockでscreen不通過、全案不採用。source時計/DSTと19–24利用枠の確認は未完了、actualJSTverified=false。関連46tests、凍結4source/protocol/result SHA一致、監査独自会計も一致。H1同値float境界5候補差等を制約に保持。統合報告：`docs/bb_night_rr1_20261007.md`。この実験で条件再探索・Pine採用なし。
時計追調査：元data/History/Importの小ファイル・ログを限定読取、時差根拠なし。`clock_followup.md` / `goal_completion_audit.md` に証拠不足と未完了要件を記録。条件付き実走を再実行せず、実JSTはData Center履歴Timeshift等の証拠待ち。
継続goal状態：BLOCKED（時計証拠待ち）。同一不足が3連続goal turn、現物7metadata時計キー0/Import0・actualJSTfalse・全担当completedを再確認し、追加の安全な進展手段がないためblocked監査を適用。研究結果は条件付き不採用のまま保持。解除に必要な情報はData Center対象履歴のTime zone/Timeshift、importの場合は元時計/Shift/DST。研究完了と実JST適合完了を同一視しない。

2026-10-07 `bb_night_plan_20261007`：ユーザーの利用条件を「日本時間の夜に全通貨合計2〜3回」として追加。主担当=条件整理/台帳/計画、data担当=保存時計の読取調査、研究担当=最大2新規候補の計画提案のみ。状態：NEEDS_EVIDENCE / PLAN_ONLY。暫定夜窓19–24JSTは回答待ち。source時計/DSTは未確定でJST成績を未算出、project TimeZone=9/0の差を保存Historyの時計証拠としない。公式標準GMT+0とローカル実値を区別。評価にはゼロ夜を含む平均/中央値/0件率/2件以上率/同時機会/24時保有を入れ、夜entry制限の状態で再生する。旧赤字方式の高頻度化だけを採用としない。計画：`docs/bb_night_research_plan_20261007.md`。実装/実走/採用、有料AI、Pine変更、実注文、Git公開なし。

2026-10-07 `btc_spot_rr1_20261007`：ユーザー依頼の「Forex Testerでビットコイントレード」を、BTCUSD保存履歴による現物買いのみ・全決済RR1のバックテストとして進める。
主担当=結果前計画/台帳/統合報告、data担当=原M1品質/収録カレンダー/tick限定照合、研究担当=専用runner/cache/tests/protocol、独立監査担当=別実装再計算/validation/audit。最大同時4担当。
状態：VERIFIED_DESCRIPTIVE / RESEARCH_SCREEN_FAILED。原M1 4,309,797本（2017-05-09～2026-10-06）、全件OHLC不整合なし、24/7基準の欠落640,803分。固定4h上昇+1h押し目案とHTFなし比較、仮費用2ケース、3区分の12ケース実走exit0・15境界tests成功。主案通常は2018–20/2021–23/2024–2026-10-06で10/70/57件、費用後PF0.2446/0.7059/1.2165、USD純損益−137.30/−283.63/+125.11、費用増加の最新はPF1.0334/+19.25。両後期件数基準未達・2021–23赤字、screen不通過・採用false。独立監査の別実装で全4,309,797 M1/3,770signals/14,184decisions/1,122trade観測/279,049equity観測/985,811数値・全M1-DD・年別・screen一致、凍結7SHA一致。初期週末欠落、現物feed/timezone/全価格side/実費用未確定を明記。結果による条件変更、Pine移植、実注文、外部公開なし。統合報告：`docs/btc_spot_rr1_20261007.md`。

2026-10-06 `yosuga_daily_time_20261006`：ユーザー依頼の「日・時間によって新規取引を休む」を、10/3よすが機械近似のRR1エントリーを保って追加する。
主担当=仕様凍結/台帳/統合報告、研究担当=新runner/tests、data担当=保存cache/mask/時刻監査、独立validator=境界と会計再現、auditは後続段階。
状態：VERIFIED_REJECTED_DESCRIPTIVE / AUDITED_REJECTED_DESCRIPTIVE。不採用研究として引渡し可、未解消の重大実装不一致なし。baseline/daily/hourly/combinedの4方式、前カレンダー日および直近完了1hの方向効率0.30、hourly費用risk比<=0.20を固定。29tests成功、実走168ケースexit0、独立全再計算exit0 ALL_MATCH（875取引観測/2,280ledger/42baseline同一/168prefix/24集約・CI・選抜一致）。学習3案は全7基準不通過・選抜0・final_confirmation null。
日次/時間/両方の通常PF_Rは2020–22=0.741/0.714/0.764、2023–24=0.644/0.467/0.378、2025=0.435/0.592/1.564。2025両方は3取引+0.634R、stress2取引−0.335Rなので採用不可。保存時計00境界、時差不明のため名付き市場時間を使わない。7通貨2020–2025既閲覧、trainのみ選抜、後期は固定記述診断。閾値再探索・Pine移植なし。原資料/旧コード/Pine保持。統合報告：`docs/yosuga_daily_time_rebuild_20261006.md`。

2026-10-03 `yosuga_channel_20261003`：ユーザー指定のYouTube `@fxyosuga` からよすが式を一次資料で再構築し、費用後の優位性を評価する。
担当：主担当=計画凍結/台帳/統合報告、source研究担当=本人動画字幕5件・PDF2件/出典仕様、data担当=原履歴・保存M5の読取監査、build研究担当=新runner/tests/protocol案、独立検証担当=validation/独立再現。最大同時4担当を段階起動。
状態：VERIFIED_REJECTED_LIMITED_APPROXIMATION。2026-10-03 21:08 JST、独立検証・品質監査の事前確認と12behavior tests後にprotocol/code/tests/sourceのSHA256を凍結。実走126ケースexit0、独立全再生exit0 ALL_MATCH、監査は限定した不採用研究として引渡し可。
主RR1は2020–22/2023–24/2025で139/94/45決済、通常費用後PF_R 0.576/0.670/0.390、netR −38.567/−17.276/−20.639。補助次ライン・転換直後比較も全後期screen不通過、選抜0。独立3,182,106M5/1,019,022M15・998候補signal（方式重複あり）・1,908取引観測（費用重複あり）・18,834,138個別MTM行・18合算/CI/gates一致、監査側も3,960集計数値一致。未解決の重大実装不一致なし。
2022基準動画のM15/M5順行・水平線・転換後押し戻りへ数値条件と追加制約を置いた機械近似。本人PDF2件/公開字幕5件の34証拠SHAを保存。2024以降の建値・ライン・ナウキャスト・SLTP更新と世代差を別記し、原典全体と最新版の優位性は未再現条件/真holdout不足のため判定保留。旧yosugaのMA条件・成績を根拠にしない。全期間既閲覧、通常metadata spread/ストレス1.5倍、スワップ未実測、時刻帯/価格side未確定。欠損M5保有と丸欠けgapを区別して診断。元履歴・旧研究・Pineを保持、有料API・実注文・Git公開なし。統合報告：`docs/yosuga_channel_reconstruction_20261003.md`。

2026-10-03 `bb_event_edge_20261003`：ユーザーが抽象方針（BB到達の予測力→確認待ちの価値→費用後採算）による研究を承認。
保存済み2020–2025年7通貨M5を再利用。Stage AではBB3の一局面単位イベントと過去情報だけで選ぶ非BB対照を比較し、主6足後の反転方向値動き・順逆行・固定/移動中心・ATR境界到達を計測。Stage Aの事前基準を満たしたときだけStage Bの3時点・RR1・費用1/1.2pipを比較する。
主担当は計画承認/台帳/統合報告、研究担当は新runner/tests/仕様/結果、独立担当はvalidationと独立証拠、監査担当はaudit/data_inventoryを所有。監査担当は既存Astra子担当へ役割指示を渡した運用で、カスタム設定自動読込の証明ではない。
最終品質監査：AUDITED_REJECTED_DESCRIPTIVE。不採用研究として引渡し可、未解決の重大実装不一致なし。
状態：VERIFIED_REJECTED_DESCRIPTIVE。Stage Aは凍結後実走exit0・56,212起点。独立56,212起点/対照・5,846,048観測数値・全足BB/ATR因果再構築・28prefix・468集計/CI/gates・450,695追加項目一致。主6足後のpaired反転方向平均は2020–22 +0.200pip、2023–25 +0.460pipで、1pip控除の観察スコアは両期間負。既定screenは両期間通過したが、過去controlへ後続event方向を与える比較にはBB算定窓との重なりによる条件づけがあり、比較差を独立予測/因果効果と解釈しない。これは次研究へのscreenで採用承認ではない。
Stage Bは3方式（タッチ/反転足/突破確定後の次始値）・RR1・元起点母集団/未入場0・各通貨1保有・通常1pip/stress1.2pipを結果前に凍結。11behavior tests成功、84ケース実走exit0。独立103,300signals・125,046取引観測（2費用条件の重複含む）・337,272起点台帳行・18,834,138MTM行・28prefix・12合算曲線・待機差CI一致、補助62,619項目一致。合計決済数/費用後PF_Rはタッチ41,346/0.834、反転16,292/0.757、突破4,885/0.684。全方式・両期間とも利益通貨0/7、経済screen0/3、待機価値screen0/2、不採用。各方式がそれぞれ確定時中央線TPを固定するため、比較は待機とTP更新の売買方針差で、待機単独の因果効果ではない。全期間既閲覧、Pine・元履歴・旧実験保持、有料Jev・実注文・Git公開なし。統合報告：`docs/bb_event_edge_20261003.md`。

2026-10-01 `bb_reconsider_20261001`：ユーザーのBB再検討依頼を受け、現在の反転確認方式の低頻度とコスト負担を先に診断する。
2020–2025の保存済み7通貨M5特徴量・旧取引明細を再利用し、入力SHA256を確認。新しい段階別計数を現行候補と照合し、旧RR1・1pipの1,225決済との一致を要求する。
主担当は台帳/統合報告、研究担当は新診断runner/tests/仕様/結果、独立検証担当はvalidation、品質監査担当はauditを所有する。
今回の工程は原因診断と最大3つの次案設計。新案を検証済みと扱わず、条件を無制限に探索しない。旧Pine・原履歴・旧実験を保持し、有料Jev再送・注文・Git公開は行わない。
状態：VERIFIED_DESCRIPTIVE_DIAGNOSIS / AUDITED_DESCRIPTIVE_DIAGNOSIS。全1,658候補・1,225約定・7通貨終値MTM・段階別件数を独立照合。主因は初期勢い除外70,996件、突破後幅不足5,952件（78.21%）、準備極値更新取消9,167件。1通貨月平均2.43件、費用前+14.92R/費用227.20R/費用後−212.28R。6診断tests成功。低重大度の幅区分境界をv2で補正、初回結果保持、主成績不変。
統合報告：`docs/bb_reconsider_20261001.md`。次の優先比較は反転陽陰線確定後の次始値へ前倒しする案であり、未実装・未検証。過去閲覧期間の記述分析であり未使用holdoutではない。

2026-09-26 `tamukai_stocks_no_dow_pine_20260926` indicator変更：ユーザーから旧strategyの `array.get` Index20/size20 実行エラー画像とindicator化依頼。
旧strategyは保全し、使用対象を `scripts/tradingview/research/tamukai_stocks_no_dow_rr1_indicator.pine` に変更。注文台帳/SL配列を廃止した単一仮想保有、確定足で翌始値→gap→SL優先→TP→次シグナルの順。既存no_dow条件/RR1/価格履歴を維持。
表示専用のためStrategy Tester集計なし、当日のEntry/決済表示は日足確定後。Pine担当=新indicatorのみ、主担当=tests/docs、監査担当=既存audit追記。旧strategyの修復や実機成功とは扱わず、indicatorもTV_UNVERIFIED・研究不採用を維持。
関連15tests成功、独立の仮想状態遷移で自然決済495件と元Python一致（期末強制決済4件は対象外）、invalidgap3見送り。これはPine実行証明ではない。

2026-09-26 `tamukai_stocks_no_dow_pine_20260926`：ユーザーの明示依頼で高安切上げなしno_dowを研究用Pineへ移植。不採用判定を維持し、合格戦略の本番移植とは分離。
主担当は計画/静的tests/画面確認、Pine担当はresearch下のstrategyと導入手順、監査担当は独立信号照合とaudit。
21SMA/直前3足押し目・高値突破/翌始値/固定SL・全決済RR1、1銘柄日足。価格ラベルと履歴線あり。TradingViewのgap・同足両到達・数量・期間末・配信差を明記。
TradingView匿名新規エディターへの全文貼付一致を確認したが、Add to chartでログイン要求。コンパイル・表示・損益は未確認（TV_UNVERIFIED）。外部注文・公開・有料AI再送なし。
成果物: `scripts/tradingview/research/tamukai_stocks_no_dow_rr1_strategy.pine`、`docs/tamukai_stocks_no_dow_pine.md`。元Python・保存CSVは不変。独立23,140足/1,184素信号・SL一致、関連16tests成功。監査は研究用近似移植・TV_UNVERIFIEDで限定引渡し可（同実験audit.md）。採用/実機検証成功には昇格しない。

2026-09-26 `tamukai_stocks_deep_20260926`：ユーザー『もっと深く研究』により既存学習取引の費用/SL幅/翌始値gap/保有期間を分解して6仮説を固定。
Ponytailで元の決定的会計を再利用。主担当diagnose_stock_pullbacks.py/統合報告、研究担当deep runner/tests/protocol、独立担当validation/頑健性、監査担当data_inventory/audit。
既存no_dow学習は実取引費用前63,132円/費用33,876円/純益29,256円。実約定SL幅2–4%部分集合53件の好成績を仮説材料として、信号時幅2–4%条件を追加（訓練内探索、事後部分集合を新戦略成績と呼ばない）。
6案はトレンド強度・浅い押し・強い引け・信号時SL幅2–4%・強度+浅い押し・強度+SL幅。RR1/翌始値固定。
訓練50件/PF1.1/黒字/DD20%/stress黒字→適格のみ2020–22で100件等→最大PF1案選抜保存→2023–25確認。事前固定reference no_dowのみ別枠後期/9年記述追跡、採用への昇格なし。
実走exit0。6案中risk_bandのみ訓練97件/+42,176円/PF1.275/stress+21,983円で通過、検証82件/−500円/PF0.996/stress−17,102円で不通過。selection none、6案の最終確認なし。
固定no_dow比較9年499件/+422,727円/PF1.297/DD14.20%、stress+292,315円。ただし学習落ちの参考追跡で採用に昇格しない。黒字銘柄利益の51.23%は日立、1株除外は10/10黒字。PF95%区間は3月[1.010,1.696]/6月[0.994,1.653]、有効性確定としない。
独立380ケース/4,096取引観測/366,340MTM行/1,965,274数値/5,612prefix/旧360CSV一致。頑健性11群、費用再計算220sleeve一致。
月block bootstrap/費用損益分岐/銘柄集中とleave-one-outを診断。全期間既閲覧/保存データの品質制約を継承。状態: AUDITED_REJECTED_VALIDATION_DATA_LIMITED。監査担当も独立再生/頑健性11群を再現。関連21testsと画面切替成功。報告 `docs/tamukai_stocks_deep.md`。Jev再送・外部API・実注文・Pine移植・Git公開なし。

2026-09-26 `tamukai_stocks_jev_20260926`：ユーザー指定によりJevを結果評価・候補選抜へ使用する日本株押し目の追加研究。
既存baselineと3候補だけを固定。訓練2017–19で通常50件/PF1.1/黒字/DD20%以内を満たす候補についてJevが選抜、選抜保存後のみ後期を確認する。全滅時は停止。
保存済みYahoo大型株10銘柄snapshotを再利用、全期間既閲覧とSony等の品質問題を引き継ぐ。
開発担当は新runner/tests/protocol、独立担当はvalidation、監査担当はdata_inventory/audit、主担当はJev連携/台帳/統合報告。
Jevは集計結果と制約だけを受信、売買・損益計算には使用しない。新実験最大2回、65,536tokens/回引当・200円/USD仮定で最大約1.10円、上限2円。旧実験の予算台帳は変更しない。
訓練実走exit0。no_dow166件/+29,256円/PF1.074/stress−4,090円、前日高値79件/−39,627円/PF0.754、SMA63案129件/−24,236円/PF0.920。全候補不適格、後期計算なし。
独立100ケース/876取引観測/73,300MTM行/394,178数値一致、921信号/1,398prefix一致。
Jev1回試行HTTPError・回答なし、追加読取GETmodelsは403。自動再送せず失敗保存、選抜JSONなし。約0.551円の保守引当を保持、実usage不明。
状態: REJECTED_TRAINING_DATA_LIMITED / JEV_FAILED_NO_SELECTION。数値研究とAI評価失敗を分離。報告: `docs/tamukai_stocks_jev.md`。実注文・Pine移植・Git公開なし。

2026-09-26 `tamukai_stocks_daily_20260926`：ユーザー依頼の日本大型株10銘柄・日足上昇中の押し目買いを単一条件で記述検証。
Ponytailにより21SMA/確定ダウ/3日高値回復・翌日始値/全決済RR1に限定、最適化なし。
主担当はデータ取得・台帳・統合報告、研究担当は専用runner/tests/仕様、データ担当は品質台帳、独立担当はvalidation、監査担当はauditを所有。
データ品質に基づき結果閲覧前に2015開始案を2017開始へ変更。2016-07-12からwarmup、2017–19/2020–22/2023–25と9年連続を評価。
Yahoo後方調整OHLCに休場ダミー・古い欠損・2件包絡異常があり、元JSON保持、休場除外、期間縮小、2件高安修復をmanifest保存。修復は別ソースで裏付け。
Sonyスピンオフ調整を復元できないため10株集計は参考価格損益、Sony除外9株と既知調整問題3銘柄除外7株も併記。
実走exit0、通常費用9年165取引/勝率50.30%/PF0.9975/−980.18円、最大終値MTM DD7.13%。各片道0.2%では−34,049.26円。
2020–22は52件/PF0.935/赤字、2023–25は59件/PF1.302/黒字。両期間の件数・前期収益基準不通過、採用なし。
独立再計算160ケース/740取引観測/175,840個別MTM行/48集約/108年別指標一致、全261信号/420prefix一致。関連6tests成功。
状態: AUDITED_REJECTED_DESCRIPTIVE_DATA_LIMITED。監査担当も独立参照計算927,256項目の一致を再確認、参考損益・不採用研究として引渡し可。
初期100万円・端株許容、配当税なし。実注文・有料AI判断・Git公開なし。
統合報告: `docs/tamukai_stocks_daily.md`。品質監査所見は同実験audit.mdに記録。

2026-09-25 `bb_alternatives_2020_2025_20260925`：ユーザー指定により同じ2案+現行RR1を2020〜2025年へ延長。
戦略・閾値・コスト1/1.2pipは変更せず、2019年12月をウォームアップに元履歴から再作成。7通貨の年別・6年連続・2023〜2025重複照合を実施。旧成果物は保持。Jev追加呼出し・Pine変更・git公開なし。
実走336ケースexit0、前回3年重複42ケースの明細・MTM照合一致。6年コスト1pip: 現行1,225件/50.20%/PF_R0.708、BB2復帰108,051件/50.44%/0.770、W/M3,653件/47.58%/0.765。全案すべての年でR純損益負、2候補は数値基準未達。関連67tests成功。
初回は既存Numbaキャッシュのimport経路不整合で損益計算前に停止。importのみ修正し失敗manifest保持、同じ仕様で再実行。原履歴と旧実験コード/Pineは不変。独立照合・品質監査は同実験文書参照。
独立再計算336ケース・561,796取引観測・336個別MTM・48集約/合算曲線・62ゲート一致。重複42通貨別ケースと6集約も一致。不採用研究として完了、6年表示・2020年切替をダッシュボードで実確認。

2026-09-25 `bb_alternatives_20260925`：公開資料に基づくBB反転2案をユーザー依頼でバックテスト。
BB20/±2σの終値バンド内復帰（中央線TP）とW底/M天井の確定ピボット後ネックライン突破（極値SL・1R TP）、現行RR1対照。原典そのものではなく決済等を固定したFX・RR1派生版。
7通貨・2023〜2025年・M5、コスト1pip/1.2pip仮定、年別flatと3年連続。既閲覧期間であり真の未使用holdoutではない。2案限定、成績を見た閾値変更なし。
開発担当は新runner/tests/仕様/結果、独立担当はvalidation、表示担当は既存ダッシュボード、主担当は台帳とJev補助コードレビュー。Pine・実注文・git公開は行わない。
実走168ケースexit0。3年コスト1pipでBB2復帰52,642件/50.60%/PF_R0.771/-6,849.15R、W/M1,768件/47.51%/PF_R0.754/-252.43R。両案とも2024/2025の収益基準未達、採用なし。
独立再計算168ケース・220,170取引観測・168個別MTM・24集約/合算曲線・22ゲート一致。主担当関連64tests成功。Jevは補助レビュー1回追加（売買利用0）、累計usage概算7.30円/引当448.11円、3回上限消費済み。ダッシュボードの今回欄と年別切替を実画面で確認。

2026-09-25 `bb3_jev_refine_20260925`：追加改善の途中でユーザーが「Jevはトレードでなくコード開発・検証に」と明示。
未実行の18案AIゲート比較を撤回し、終値維持・5pip利幅・減速の3段階×RR3種の9案をルールのみで比較する仕様rev2へ変更。
売買は全案次足始値、AI応答や推論待機なし。Jevはコードの仕様適合・未来参照・検証漏れの補助レビューだけ。
主担当は仕様/レビュー、研究担当は新runner/tests、独立担当はvalidation、表示担当は既存ダッシュボードに新工程を追加。
元Pineと前回の実験記録は保持。2023選抜を保存後に2024/2025評価、全期間既閲覧、事後閾値変更なし。結果は同実験文書へ保存する。
実走672条件exit0、9案すべてR純益は負。2023選抜の終値維持+5pip/RR1は3年112件/47.32%/PF_R0.681、2024/2025件数37/30で採用基準未達。関連116tests成功。
Jevはコードレビューのみ2回、追加usage概算0.11円、前回込み7.25円/最大文脈引当447.56円（200円/USD）。一時的なWindows保存競合のみ修正して再走、売買仕様は不変。独立照合/監査は同実験文書参照。
独立再計算672ケース・12,128取引観測・672個別MTM曲線・96集約・96合算曲線・18ゲートが一致。最終監査はAUDITED_REJECTED_DESCRIPTIVE。不採用研究として完了し、現行Pineは維持。

2026-09-25 `bb3_jev_20260925`：ユーザー指定Jev実判断・予算500円で現行BB反転候補とRR1/1.3/1.5を比較。
7通貨2023–2025、1pip/+0.2、AIあり/なしの追加1足待機を揃え、条件・予算・失敗停止を先に凍結。
Jev811送信/808有効/3応答検証失敗、17未送信で停止。実usage計算約7.14円、最大文脈引当約446.46円（200円/USD）。
run exit0。現行RR1は629件/47.38%/PF_R0.619、同待機AIなし554件/51.08%/0.752、Jev部分375件/50.67%/0.741。
全件有効判定が揃わずNEEDS_EVIDENCE。部分成績も採用基準不通過。既存Pine・通知・文字サイズは変更しない。
ユーザー要請の読み取り専用・2秒更新ダッシュボードをlocalhost:8768に追加。独立検証/品質監査は同実験文書参照。
独立検証は392条件/13,680取引観測/392MTM曲線、56集約・42年別DD・20gateが一致。部分会計は照合済みだが、Jev応答欠測のためPARTIAL_FAILURE_NO_ADOPTION。今回の探索終了。

2026-09-23：ユーザー指定RR1でBB反転確認の現在チャート仮想勝率を追加。
確定候補の次の連続足始値、直近確定中央線固定TP、対称SL、全決済・1保有、同足両到達SL優先、窓越え始値。
往復コストは仮定1pip（変更可能・GMO実測でない）、純益正のみ勝ち、未決済別表示。11通貨には集計を追加しない。
Pine担当がPine、主担当がtests/docs、監査担当が読取照合を担当。既存サイン・通知・軽量化は維持。
独立参照モデル・構造検査で確認し、TradingViewコンパイル・速度・実機数値は未確認。研究用/TV_UNVERIFIED。

2026-09-22 BB反転確認インジケーターの候補条件を限定改良。
最初の突破足で終値も突破を維持し、参考価格・確定終値の両方から前足中央線まで最低幅を要求する。
TypeSafe/Ponytail方針に従い候補判定だけを共通関数化、チャートと11通貨一覧へ適用。外部AI推論は追加しない。
主担当はPine/tests/docs、独立監査担当は読取レビュー。旧PFインジケーターと元履歴は変更しない。
関連99ローカルtests通過。Forex Tester収益比較・TradingView実機確認は未実施、研究用/TV_UNVERIFIEDを維持。
独立読取監査は共通判定・取消優先・失敗突破の消費を確認し、阻害不具合なし。反転確認26testsを独立再実行して成功。

2026-09-19 `bb3_regime_20260919`：ユーザー要請のH1トレンド/ボラティリティ制限を新規固定比較。
現行BB/包み足の2基準それぞれにtrend/vol/bothの計6候補。確定H1 SMA20の3本差/H1ATR14が±0.25以上の逆方向を拒否。
M5 ATR14/直前100本ATR平均が0.5〜2.0、TR<=2.5×前ATRをvol条件とし、最初の候補足で失敗時取消。
同じGMO7通貨・2023〜2025連続・通常幅/+0.2pipsの記述検証。既閲覧データで、年別・件数・PF・勝率・純益の事前基準を固定。
研究担当は新script/tests/protocol/results、監査担当はaudit、主担当は台帳。元履歴/既存Pine/既存実験は変更しない。
実走exit0、eligibleなし。包み足bothは77件/75.32%/PF1.288/+51.925pipsで、基準115件/73.91%/PF1.462/+101.83pipsより勝率のみ上昇。
包み足volのみは111件/73.87%/PF1.485/+102.21pipsだが勝率低下・2023赤字。全6候補が事前基準不通過。30新規tests主担当再実行成功。
独立監査VERIFIED_REJECTED_DESCRIPTIVE：161万M5/133,773H1特徴量・49prefix・112取引配列・16集計・132gate一致。Pine変更なし。

2026-09-19 `bb3_gmo_2023_2025`：ユーザー指定の2023–2025暦年3年を同じ5条件/GMO通常スプレッド7通貨で記述集計。
2022-12原履歴から新読込、年越し保有継続・決済年別集計。旧学習選抜を変更する採用実験ではない。
実走exit0、baseline4213件/69.90%/PF0.982、包み足115件/73.91%/PF1.462、実体50%539件/72.54%/PF1.114。
27tests成功、baseline7明細一致。通常時間帯の狭いスプレッドを全時間帯へ固定する概算のため実約定再現ではない。Pine変更なし。
独立監査VERIFIED_DESCRIPTIVE：35明細ファイル/6,127取引、105年別行、5合算・追加コスト集計一致。全7通貨2023前半の履歴と取引を確認。

2026-09-19 `bb3_candle_shapes_20260919`：ユーザー要請のローソク足形状によるBB勝率改善を検証。
現行min3・中央線決済・SLなしを比較対象とし、信号足の方向/終値位置、実体比率、実体包み、前足高安突破の4候補のみ事前固定。
データ品質懸念3通貨を除く一覧8通貨、固定1.4/2.0pips、約3年を学習/検証/最終へ分割（既閲覧データ）。
学習で勝率+2pt・PF>=1・頻度>=30%・通貨横断黒字等を満たす最大1候補のみ後続評価。無制限探索なし。
研究担当は専用script/tests/protocol/results、監査担当はaudit、主担当は台帳と統合判断。現行Pine・元履歴は変更しない。
実走exit0、学習2023-09-08〜2024-09-08未満：baseline1,468件/66.08%/PF0.752。
終値位置310件/66.13%/0.649、実体50%173件/68.21%/0.599、包み足33件/72.73%/1.149、前足高安回復72件/70.83%/1.029（固定1.4pips）。
全候補が事前頻度基準441件未満。2.0pipsでは全PF<1、選抜なし・後続2期間未実施。27挙動テストを主担当も再実行して成功。
独立監査 `VERIFIED_REJECTED_TRAINING_ONLY`：80成果物/4,112明細を別状態実装で一致、10合算/40ゲート/16baseline一致。現行Pine変更なし。

2026-09-14 BB PFインジケーター表示保守：11銘柄のチャンス一覧を同Pine末尾に追加。
既存min3・売買・PF coreは旧凍結hash一致で不変。担当quant_pineがPine、主担当がdocs/tests、独立担当が読取レビュー。
確定source snapshot、信号優先整列、準備/保有/見送り/欠損/古い状態、任意通知の初回seed・重複抑止を追加。63ローカルtests通過。
TradingViewのチャート追加はログイン要求で未実行、TV_UNVERIFIED。利益改善の採用や実注文・Git公開ではない。

2026-09-13 新規研究 `holy_grail_first_pullback_20260913` 完了。
Linda Bradford Raschke / Laurence Connors の Holy Grail を、著者公開インタビューで確認できる
ADX14>30・EMA20への最初の押し・直前足高安の逆指値・押し期間極値SLをコアとして機械化した。
原典の新高安狙い／トレーリングは採用せず、プロジェクト既定の全決済RR1へ置換したFX限定版であり、原典完全再現ではない。
成績閲覧前のデータ監査でBars M1とtick Bidの標本不一致があったCHFJPY/EURJPY/GBPJPY/USDCHFを隔離し、
AUDJPY/AUDUSD/EURCHF/EURGBP/EURUSD/GBPCHF/GBPUSD/NZDJPY/NZDUSD/USDCAD/USDJPYの11通貨を固定。
H1/H4のfirst-only 2候補と、同時間足のrepeat比較2件だけを2010–2018学習で評価した。
固定1.8pips＋0.2pip/暦日でH1 firstは2,521件/勝率45.74%/PF0.6527/−539.53R、
H4 firstは621件/勝率47.67%/PF0.8048/−67.76R。両候補ともコスト前PFも1未満、全3学習区分赤字、
通貨横断・期待値・DD等の事前ゲート不通過。選抜0、2019年以降未評価、採用Pine移植なし。
独立検証は再実行exit0、94 JSON/206配列/16,644明細/61,622注文event/88 MTM曲線と判定を一致確認し、
`VERIFIED_REJECTED_TRAINING_ONLY`。品質監査は `AUDITED_REJECTED_TRAINING_ONLY`、限定モデルの不採用報告として引渡し可。
2026-09-14、ユーザーの明示要請により凍結仕様の研究・可視化用Pineを例外的に作成。
`scripts/tradingview/holy_grail_first_pullback_rr1_research.pine`。不採用/研究用/発注連携なしを画面表示し、
Entry/TP/SL価格付き履歴、実約定価格基準1R、補助費用後R表を実装。TradingView broker emulatorとの差を対応表に保存。
ローカル27テスト通過。実機コンパイル・表示・約定は未確認のため `TV_UNVERIFIED`、実運用承認なし。
同日の追加要請「indicatorにして」に対し、既存strategyを保持したまま
`scripts/tradingview/holy_grail_first_pullback_rr1_indicator.pine` を追加。
注文APIを使わず確定足OHLCでEntry/TP/SLを内部模擬し、価格付き履歴とsetup/entry/TP/SL通知条件を実装。
Python凍結約定関数との4,920ケース照合を含むローカル40テスト通過。状態は同じく `TV_UNVERIFIED`。
成果物: `docs/quant_organization/experiments/holy_grail_first_pullback_20260913/` と
`agent_runs/holy_grail_first_pullback_20260913/`。

2026-09-10 本タスクの新依頼「今までの考えを捨ててもいいので勝てるアルゴリズムを考案」: `daily_edge_reset_20260910` を開始。
日足FXを基本に3x3・Double Repo・ダウ決済・RR1制約を解除。中期トレンド3候補、順張り押戻り3候補、レンジ回復3候補と単純比較1件を結果前固定。
15通貨・学習2010–2018・検証2019–2022・最終2023–2026-08-31未満。全候補共通250本warmup。
固定1.8pipsとmetadata spread+0.4pipsに、仮定の保有費用0.2pip/暦日を加えた2ケースを主評価。0/1pip保有費用は感度評価。
学習3区分の損益正、PF/平均R/通貨横断/日足含み込みDDの事前基準で学習から1候補選抜し、後続期間で不合格ならfallbackなし。
研究担当は専用script/test/hypothesis/protocol/validation/agent_runs、データ担当はdata_inventory、独立検証はaudit、主担当は台帳と統合判断を所有。既存実験の結果は保持する。
第一実走exit0、最良pullback05は706件/PF1.0652/+25.71R/MTM DD43.48R。押戻り3候補の合計は黒字だが、2016–2018赤字など事前基準不通過、選抜0、後半未評価。19挙動テスト通過。
第二実験 `daily_adaptive_pullback_20260910` を別IDで開始。第一の学習結果を受けた追試であり事後選択を明記。pullback05の仮想売買成績から月初に直近24/36/60か月の確定実績だけで最大5通貨を選ぶ3候補。
最大同時5ポジション、同一構成通貨を含むポジション最大3本。実取引を見送っても仮想売買の信号生成を継続。学習から1候補のみ後続評価、fallbackなし。この追加3候補で今回の探索予算を終了する。
第一独立検証: 300成果物/11,490明細/300日次MTM/20合算、45指標prefix/600約定prefixを別実装で一致、`VERIFIED_REJECTED_TRAINING_ONLY`。
第二実走exit0、24/36/60か月の全3候補が両費用で赤字。最良adaptive60は212件/PF0.9536/−5.79R/MTM DD19.74R。過去確定成績による通貨選択でも基本pullback05より悪化、選抜0。
第二独立照合はshadow1,412明細・actual1,284明細/90成果物・324月次選択・2,118採否・90MTM/6合算一致。関連32テスト通過。
計12採用候補の事前基準通過0。学習合計黒字の押戻りは得られたが「勝てるアルゴリズム確立」は未達。後半期間・Pine移植は未実施。統合報告: `docs/daily_edge_rebuild_20260910.md`。

2026-09-10 BB系列goal継続 `bb3_context_dinapoli_deceleration_20260910`：前ターンは待機方式の悪化を独立確認した進捗。
エントリーを遅らせずDMA3×3の逆行減速を判定。min3 baseline、売買方向のDMA傾き変化が正、傾きが利益方向または減速の固定3条件。
学習選抜・改善ゲート・全9通貨共通異常前期間・二コストは前実験維持。研究担当は新仕様/実装/結果、独立担当はaudit、主担当は台帳。別の日足研究・既存Pine・元履歴は編集しない。
実走exit0、selected null。固定1.4コスト学習baseline1,146件/61.52%/PF0.576、減速420件/60.95%/PF0.667、利益方向または減速505件/60.79%/PF0.612。PF改善でも両コスト勝率は低下、目標未達。
独立VERIFIED_REJECTED：108成果物/20,770明細/12診断値、108prefix/72baseline一致、98tests通過。Pine未変更。
BB系列の同足確認・待機・傾き変化の3系統終了。次の骨格変更（BB候補生成を変えDMA主体にする等）はユーザーの方向確認を求め、勝率をPFへ読み替えずgoalは未完了。これは方向確認が必要となった初回で、blocked確定ではない。
その後の自動継続2回でも設計変更の回答はなく、完了監査の不採用と未承認の状態を再確認。初回を含む連続3ターンで同じ方向確認待ちのため、goalをblockedへ更新する。目標達成ではなく、BB前提を変更してよいかのユーザー判断待ち。Pine変更・追加探索なし。

2026-09-10 goal継続 `bb3_context_dinapoli_wait_20260910`：前ターンは同足DMA確認の不採用を独立に確定した進捗。
BB候補が確定してからDMA利益側回復を最大3/6本待つ2候補＋min3 baselineを比較。待機は発注ではなく、確定後の次足始値で発注を模擬する。
距離3pips未満・中央線到達・既存見送り理由・gap・期限超で取消。結果前仕様、学習1候補選抜、fallbackなし、コスト/通貨横断/頻度の改善基準を前実験から維持。
研究担当は新実装/仕様/結果、独立担当はaudit、主担当は台帳・Pine判断。既存Pineと元データは未変更。未使用評価とは呼ばず、改善未達のgoalを維持。
実走exit0、selected null。学習固定1.4コスト：baseline1,146件/61.52%/PF0.576、wait3は173件/57.80%/PF0.411、wait6は301件/57.48%/PF0.493。
両コストで勝率/PF/平均損益が悪化し、wait6は取引頻度基準を満たしても不採用。DMA候補の後半は未評価。
独立VERIFIED_REJECTED：108成果物/19,868明細/24診断値、108prefix/72baseline一致、83tests通過。Pine未変更、goal勝率改善未達。

2026-09-10 日足ディナポリ3×3のダウ転換決済 `dinapoli_3x3_daily_dow_exit_20260910` 完了。
前実験のDouble Repo 8/10エントリーと初期構造SLを保ち、1R TPを削除。確定ピボット幅2/3で売買方向のダウ状態が一度成立後、反対状態へ新規転換した翌日始値で全決済する4候補を結果前固定。
固定1.4pips trainingの最良はDR10+Dow2で465件/勝率34.41%/PF0.9290/−18.72R/DD63.34R。他はPF0.7385〜0.8912、全4候補が対応する1R比較よりPF/平均Rを悪化。両コストで事前ゲート不通過、選抜0、validation/final未計算。
独立監査は66,096日足、30pivot状態、180成果物・6,134明細、630prefix、12集計、旧RR1比較60成果物を一致確認。判定 `VERIFIED_REJECTED_TRAINING_ONLY`。
平均保有27.20〜33.56日、最長141〜247日。swap未実装のため実運用収益ではなく、仮想1pip/日コストでPF0.480〜0.638。Pine移植なし。

2026-09-10 日足ディナポリ3×3研究 `dinapoli_3x3_daily_20260909` 完了。
公開条件を未来参照なしのDMA=`SMA(close,3)[3]`で機械化し、Double Repoの推進8日/10日の2候補と単純DMAクロス比較を結果前に固定。
15通貨、Sunday→Monday統合日足、training 2010–2018年、翌日始値約定、構造SL+0.1ATR14、全決済RR1、同日SL/TPはSL優先、固定1.4pips/metadata spreadで評価。
固定1.4pipsでDR8は604件/勝率47.68%/PF0.8932/−34.0982R/DD48.2237R、DR10は506件/勝率50.40%/PF0.9962/−0.9532R/DD28.1510R。両候補とも両コストで事前ゲート不通過、選抜0。仕様どおりvalidation/holdoutは未計算、Pine移植なし。
独立検証は15通貨66,096日足のOHLC/実時刻、90成果物・6,290明細、270prefix検査、合算指標/ゲートを別実装で一致確認。判定 `VERIFIED_REJECTED_TRAINING_ONLY`。
平均保有は17.27/19.60日、最長1,240日で、swap=0は重大な未検証制約。公式の裁量コンテキストを完全再現する判定ではない。
結果前にsegment1学習選抜→1候補のみ後半評価（fallbackなし）へ仕様確定。実走exit0、選抜0、勝率改善は未達。
学習baseline1,146件/勝率61.52%、DMA利益側15件/66.67%、クロス9件/77.78%、利益側＋傾き1件/0%。全候補が頻度・通貨横断基準を満たさず、DMA後半未評価。
2026-09-10独立監査VERIFIED_REJECTED：126成果物/18,970明細/12診断値・126prefix・72baseline一致、66tests通過。Pine変更なし。
次工程候補は「BB準備後にDMA回復を待つ」別状態仕様。未実装・未検証であり、今回の同足フィルターの棄却を覆す証拠はない。goalは未完了のまま維持する。

2026-09-09 `bb3_context_center5_20260909`：ユーザー指定の中央線最低5pipsフィルターの収益確認。
現在Pine既定（中央線決済、SLなし）を0/5pipsの固定2条件で比較する記述的評価。最適化・学習選抜は行わない。
原データ異常より前の全9通貨共通2023-09-08〜2026-08-31未満を連続評価し、独立3区分も報告（最終区分は8日短い）。原履歴は補正せず、以降の足は参照しない。
研究担当が新実装/仕様/結果、独立担当がaudit、主担当が台帳を所有。Pine再編集・公開なし。
実走exit0、独立VERIFIED_DESCRIPTIVE：144成果物/42,828明細・11診断値を別状態実装で一致、144prefix/72baseline一致、関連62tests通過。
連続期間の固定1.4pipsコスト：条件なし7,710件/PF0.645/−7,338.870pips、最低5pipsは2,997件/勝率65.17%/PF0.826/−2,253.755pips/含み0。
最低5pipsのmetadataコストPF0.782/−2,865.655pips。全9通貨の連続期間損益および全3区分合算は赤字。改善したが黒字化確認なし。等pip研究スコアであり口座金額収益ではない。

2026-09-09 損切り変更依頼：`bb3_context_structure_stop_20260909` を開始。
RR1.3を維持し、準備足〜シグナル足の方向別極値の外側を固定SLとする4候補（余白prior ATRの0.1/0.25倍×成行/指値）をSL10pipsの2比較条件と検証する。
研究担当は新実験の実装・仕様・結果、独立検証担当はaudit.md、主担当は台帳を所有する。
既存Pineは合格確認前に置換せず、Git公開・実注文は行わない。
結果前のデータ監査でGBPJPYの2026-08-31に価格約2.16（前後は約216）の桁異常を原Bars.datでも確認。自動補正しない。
新実験は影響外の2023-09-08〜2024-09-08未満の学習6条件に限定し、後半評価を停止。旧研究のGBPJPY最終年・全期間集計にも品質上の制約がある。旧学習不採用判定とは分けて扱う。
実走exit0、構造SL4候補は両コストで全件赤字、選抜0。最高PFはmarket_structure025_rr13の固定0.590（従来market固定10pipsは0.779）。
独立監査VERIFIED_REJECTED_TRAINING_ONLY：108成果物/15,112明細、構造SL10,122明細を別状態実装で一致確認、旧比較36成果物一致、72prefix一致。関連101テスト通過。Pine変更なし。

2026-09-09 BB PFインジケーターのエントリータイミング改善 `bb3_context_timing_20260909`。
USDストレート7通貨＋EURJPY/GBPJPYの9通貨、5分足、2023-09-08〜2026-09-08未満。
既定のSLなし・中央線決済を保った12候補は全てtrainingでコスト後赤字、選抜0（REJECTED）。
`agent_runs/bb3_context_timing_20260909/completed/results.json` 保存、研究実行exit0。
固定1.4pips基準のbaseline trainingは2,144件/PF0.477。Pine条件変更・Git公開なし。
独立監査VERIFIED_REJECTED：47,196明細・270成果物を照合。
別有限実験 `bb3_context_retest_20260909` の押戻り指値6候補もtraining両コストで全て赤字、選抜0、実走exit0。
指値候補の最高PFは固定コスト0.616（692件）、metadataコスト0.582。
第2実験も独立監査VERIFIED_REJECTED：44,110明細・180成果物を照合、指値13,066明細を別実装で再走、108prefixチェック一致。
計18 uniqueルール（baseline含む）で黒字化未達、Pine変更なし。
2026-09-09 ユーザーが損切り・利確条件も含む見直しを「はい」と承認。
新実験 `bb3_context_exits_20260909`：市場/押戻り指値の2方式×SL固定5/10pips・ATR1.5の3方式×中央線/RR1.3/RR1.5の3方式＋従来baseline、計19候補を結果前に固定して検証する。
同実験の実走exit0、全19候補が学習期間の両コストで赤字、選抜0（REJECTED）。
最高PFはlimit_sl10_rr15の固定0.804/metadata0.784（671件、利益通貨1/9）。
独立監査VERIFIED_REJECTED：396成果物/80,208明細、SL/TP変更49,164明細を別実装全足再走、324prefixチェック一致。
関連ローカルテスト85件通過。合計36 uniqueルール（baselineの重複を除く）で採用候補なし、依頼Pineは未変更。
今回の目的は未達。異なる決済通貨のpips集計は等pip重みの研究スコアで、口座金額損益ではない。

2026-09-08 ユーザー提示BB20/3σ逆張り `bb3_usdjpy_20260908` 完了。USDJPY5分足、2023-09-08〜2026-09-07、主担当のみ。
提示文の曖昧点を明示したモデルであり、WEMOF公式仕様とは未確認。基本の損切りなしは4,378件/勝率64.46%/PF0.748、-6,392.915pips。
補助SL5/10pipsもPF0.626/0.743。全ケース全3年損失。5テスト・14,435保存明細照合通過。
正式結果はagent_runs/bb3_usdjpy_20260908_v2/（初回数値保存エラーを修正）。詳細: experiments/bb3_usdjpy_20260908/validation.md。

2026-09-08 RR1:1.5再計算 `quant_pf15_jpy_rr15_three_year_20260908` 完了。3年・5通貨・同216条件、主担当のみ。
ユーザー指定で全利確を1.5Rへ変更。個別30件以上PF1.5達成はEURJPYの収縮ブレイク3条件（PF1.537/53件、1.536/55件、1.522/77件）。
各年損益は正だが頻度不足、全安定性条件通過0件。286,042明細照合一致、70テスト通過。
詳細: experiments/quant_pf15_jpy_rr15_three_year_20260908/validation.md。実運用採用・Pine移植なし。

2026-09-08 3年延長 `quant_pf15_jpy_three_year_20260908` 完了。2023-09-08〜2026-09-07、同216条件・5通貨。サブエージェント不使用。
前回AUDJPYのレンジ抜け失敗は294件/PF1.151、EMA20回復は397件/PF0.820。前回2候補のPF1.5は再現せず。
個別30件以上の最高PF1.449（EURJPY/79件）。安定性基準通過0件。296,191明細照合一致、56テスト通過。
詳細: experiments/quant_pf15_jpy_three_year_20260908/validation.md。Pine移植・実運用採用なし。

2026-09-08 PF1.5探索 `quant_pf15_jpy_recent3m_20260908` 完了。サブエージェント不使用。
勝率70%条件を外し、直近3か月・RR1を維持。36ロジック×6固定時間窓=216条件。
30件以上の個別PF1.5達成はAUDJPYの2件（レンジ抜け失敗PF1.752/31件、EMA20回復PF1.549/36件）。
両方とも赤字月があり安定性基準通過0件。合算75件以上の最高PF1.149。24,799明細照合一致、55テスト通過。
詳細: experiments/quant_pf15_jpy_recent3m_20260908/validation.md。実運用採用・Pine移植なし。

2026-09-08 直近3か月探索 `quant70_jpy_recent3m_20260908` 完了。サブエージェント不使用。
6/8〜9/7、5通貨、既存基本24＋当日状態12候補を固定。合算最高57.14%（49件）、GBPJPY個別75%（12件）の小標本。
取引数・月別利益を含む候補抽出基準通過0件。7,832保存明細の別計算式照合一致、53テスト通過。
詳細: experiments/quant70_jpy_recent3m_20260908/validation.md。既閲覧期間内での探索であり実運用採用・Pine移植なし。

2026-09-08 更新データでの再点検 `quant70_intraday_jpy_refreshed_20260908` 完了。ユーザー指示によりサブエージェント不使用。
NZDJPYの長期履歴が揃ったため対象を5通貨に拡張。全通貨2026-09-07まで、固定12候補を全4期間で記述的に再評価。
最高検証勝率47.09%、全期間基準通過0件。441,358明細照合一致、112テスト通過。Pine移植・実運用採用なし。
前回4通貨の2010–2022集計は完全再現。詳細: experiments/quant70_intraday_jpy_refreshed_20260908/validation.md。

以下は更新前の実験記録（NZDJPY除外理由は当時の履歴状態）。

円クロス限定追試 `quant70_intraday_jpy_20260908` を開始。AUDJPY・CHFJPY・EURJPY・GBPJPYの4通貨。
同じ当日12候補を固定し、対象範囲だけ変更。NZDJPYは2018年4月のみで除外、USDJPYは対象外。
利益通貨数は8/11相当以上の3/4、それ以外の条件は維持。実走完了exit0、最高勝率46.88%、全12候補不採用。
詳細: experiments/quant70_intraday_jpy_20260908/validation.md。275,531取引の独立照合一致、関連109テスト通過。

2026-09-08追加依頼: 当日の動きを考慮する新実験 `quant70_intraday_20260908` を開始。
12候補＋対応する当日状態ゲートなし比較12件＋単純基準1件。Astra研究・独立検証に分担。
当日方向・前日高安・序盤レンジ・既消費値幅を確定情報だけで扱い、RR1と元の合否基準を維持する。
状態ゲートの追加が学習・検証両方で勝率と期待値を改善する条件も要求する。
実行完了(exit0): 検証最高44.32%、12候補全件不採用。対応比較より検証勝率・期待値がすべて悪化。
関連96テスト通過。758,882明細の独立照合完了(VERIFIED_REJECTED)。詳細: experiments/quant70_intraday_20260908/validation.md。

組織構築完了後、ユーザーの依頼により勝率70%以上・RR1全決済の有限探索を実施。初回24候補は全件不採用。
実験ID: quant70_20260908。ローカルForex Tester検証、合格後のみTradingView移植。

|項目|担当|状態|成果物|
|---|---|---|---|
|担当設定・運営規約|研究責任者|完了・CLI設定受理確認|.codex/agents/、charter.md|
|初回データ調査|データ担当|完了・端点/件数確認|data_inventory.md|
|組織の独立監査|品質監査|完了・指摘修正確認|organization_audit.md|
|新規仮説と実験計画|研究開発+責任者|24候補仕様固定・実行完了|experiments/quant70_20260908/|
|独立バックテスト|独立検証|完了・987,869明細照合一致・全件不採用|experiments/quant70_20260908/validation.md|
|合格戦略のPine移植|TradingView移植|基準通過0件のため実施しない|なし|

組織設定の作成と、担当指示を渡したサブエージェントの初回調査・監査を完了した。
6役割TOML/JSON/参照先の整合確認と、CLI 0.144.5の設定受理を確認した。
カスタムTOMLのアプリ内自動読込、全工程の自律実行、収益性はまだ確認していない。
2026-09-08の追加依頼で本格研究へ進んだ。研究・検証担当をAstra/highで起動。
