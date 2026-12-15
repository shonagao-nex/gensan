# 真空度の記録とグラフ表示

`vacuum.py` による真空度の記録と、`plot.py` によるログのグラフ表示。

## 使用環境

- Python 3、pyserial、Matplotlibの導入済み環境
- 記録用の真空計とUSBシリアル接続、およびシリアルデバイスへのアクセス権
- グラフ表示用のデスクトップ環境、またはGUI転送可能なSSH接続

## ファイル構成

| ファイル・ディレクトリ | 用途 |
|---|---|
| `vacuum.py` | 真空計からの圧力取得とログ保存 |
| `plot.py` | 1～2本のログのグラフ表示 |
| `logs/` | 計測ログの保存先 |

## 真空度の記録

### 自動ファイル名による記録

Piのターミナル、またはSSH接続先での実行。

```bash
cd ~/gensan/control/vacuum
python3 vacuum.py
```

- 起動直後からの圧力取得と、その後の各取得処理後に30秒の待機
- スクリプト配置先の `logs/YYYYMMDD_HHMMSS.log` への保存
- `logs/` が存在しない場合の自動作成
- 正常に取得した圧力のターミナル表示とファイルへの即時書き出し
- `Ctrl+C` による終了と、通信ポート・ログファイルの解放

### 保存先を指定した記録

```bash
python3 vacuum.py logs/measurement.log
```

指定先への追記保存。相対パスの基準は実行時の作業ディレクトリ。保存先を明示した場合、親ディレクトリの事前作成が必要。

### 通信設定

| 項目 | 設定 |
|---|---|
| ポート | `/dev/serial/by-id/usb-Prolific_Technology_Inc._USB-Serial_Controller-if00-port0` |
| 取得コマンド | `$PRD` と復帰文字 |
| 応答タイムアウト | 0.5秒 |
| 取得後の待機時間 | 30秒 |

ポートの確認方法。

```bash
ls -l /dev/serial/by-id/
```

接続機器と設定が異なる場合、`vacuum.py` 内の `SERIAL_PORT` の変更が必要。

### ログ形式

```text
2026/12/15 14:30:00  1.23e-04 Pa
2026/12/15 14:30:30  1.20e-04 Pa
```

各行に取得日時・圧力・単位を記録。通信時間に応じた取得間隔の変動。

## グラフ表示

### 1本のログの表示

```bash
cd ~/gensan/control/vacuum
python3 plot.py logs/measurement.log
```

指定ファイルの事前存在が必要。記録中のログにも対応。

### 2本のログの比較

```bash
python3 plot.py logs/measurement1.log logs/measurement2.log
```

上下2段での表示。2本目の最初の有効データを1本目の最初の有効データの時刻に合わせた比較。横軸は1本目のログの時刻基準。

### 表示と操作

| 項目 | 内容 |
|---|---|
| 縦軸 | 圧力（Pa）の対数表示 |
| 横軸 | 時刻 |
| 自動更新 | 5秒ごとのログ再読み込み |
| 終了 | グラフウィンドウを閉じる操作 |

右側の `Time range` による表示範囲の選択。

| 選択肢 | 表示範囲 |
|---|---|
| `20 min` | 最新データから過去20分 |
| `1 hour` | 最新データから過去1時間 |
| `4 hours` | 最新データから過去4時間 |
| `24 hours` | 最新データから過去24時間 |
| `All` | 全期間（初期設定） |

全期間以外の基準は、1本目のログの最新の有効データ時刻。

不正な日時・数値、非有限値、ゼロ以下の圧力の表示対象からの除外。

## 記録と表示の同時利用

ターミナル1での記録開始。

```bash
cd ~/gensan/control/vacuum
python3 vacuum.py
```

ログ生成後、ターミナル2で実際のファイル名を指定して表示開始。

```bash
cd ~/gensan/control/vacuum
ls -lt logs/
python3 plot.py logs/20261215_143000.log
```

上記ファイル名は例。グラフ終了後も記録は継続。記録終了にはターミナル1での `Ctrl+C` が必要。

## エラーと状態表示

| 表示 | 意味・確認内容 |
|---|---|
| `No response from the gauge` | 応答なし。電源・配線・ポート・通信設定の確認 |
| `Invalid gauge response` | 圧力への変換失敗。応答内容と通信仕様の確認 |
| `Serial communication ... failed` | 通信エラー。デバイスの存在とアクセス権の確認 |
| `Could not save the vacuum log` | ログ保存関連のエラー。保存先の存在と書き込み権限の確認 |
| `log file not found` | 指定ログの不存在。ファイル名とパスの確認 |
| `waiting for data` | 表示可能なデータの到着待ち |
| `waiting for log 1` | 比較基準となる1本目のデータの到着待ち |
| `unable to read log` | ログ読み込み失敗。ファイルの状態と読み取り権限の確認 |

無応答・圧力変換失敗時は、その回の保存を省略して計測継続。通信・保存エラー時は終了コード1での終了。

## ヘルプ

```bash
python3 vacuum.py --help
python3 plot.py --help
```
