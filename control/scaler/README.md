# スケーラーの使い方

通常はWeb版を使用し、Web接続が利用できない場合はターミナル版の `cui.py` を使用。両方を同時に起動せず、切り替える際は使用中のプログラムを停止。

## Web版

Raspberry Piのターミナル、またはSSH接続先で起動。

```bash
cd ~/gensan/control/scaler
bash counter_web.sh start
```

同じネットワークのデバイスで次のURLを開く。

<http://IPアドレス:8081/>

| ボタン | 操作 |
|---|---|
| Start | 計測を開始 |
| Stop | 計測を停止 |
| Reset | カウントと計測時間をゼロに戻す |

表示は約0.2秒間隔で更新。

ブラウザを閉じても計測は続行。

サーバーの状態確認と停止は、次のコマンドで。

```bash
bash counter_web.sh status
bash counter_web.sh stop
```


## ターミナル版

Web版を停止してから起動します。

```bash
cd ~/gensan/control/scaler
bash counter_web.sh stop
python3 cui.py
```

起動すると直ちに計測が始まり、約0.2秒間隔で結果を表示。

| 表示 | 内容 |
|---|---|
| Count | パルスの累積カウント数 |
| Time | 計測開始からの経過時間（秒） |
| Current | 計測開始からの平均電流 |

`Ctrl+C` で終了すると最終結果が表示。

Web版に戻す場合は、`cui.py` を終了してから `bash counter_web.sh start` を実行。


## 計測と保存

両方ともBCM GPIO 5の立ち上がりパルスを計数し、平均電流を「カウント数 ÷ 計測時間 ÷ 10」で計算。

画面上の単位表記は `nQ/s` 。機器が1カウントあたり0.1 nCを出力する設定なら、計算結果はnAに相当。換算設定は接続機器で確認。


## ログ

```bash
cd ~/gensan/control/scaler
bash counter_web.sh status
tail -n 50 "${XDG_STATE_HOME:-$HOME/.local/state}/gensan-scaler/counter_web.log"
```

必要に応じて、サーバーを停止してから直接起動すると、エラーをターミナルで確認可能。

```bash
bash counter_web.sh stop
python3 counter_web.py
```

直接起動したサーバーは `Ctrl+C` で停止。

