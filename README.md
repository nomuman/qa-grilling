# qa-grilling

[English](README.en.md)

動画を送信した直後に通信が切れ、利用者がもう一度「投稿」を押しました。サーバーが最初の動画を受け取っていたら、タイムラインには何件表示されるでしょうか。

`qa-grilling` は、短い仕様からこうした判断が必要な場面を探すレビュー用スキルです。[動画アップロードの例](examples/video-upload-review.md)では、送信から投稿確定までを図にし、同じ操作をやり直しても投稿が1件に保たれることを受け入れ条件にしています。

## 試す仕様

```text
$qa-grilling 次の仕様を standard、one-shot でレビューしてください。
利用者は500 MBまでの動画を選べます。アプリは動画を圧縮してバックグラウンドで送信し、
成功したらタイムラインに表示します。返信が届く前に通信が切れた場合を重点的に確認してください。
```

この例での受け入れ条件は「最初の投稿がサーバーに届いていたら、送り直しても表示は1件」です。開発側では次の2通りを試せます。

| 通信が切れた時点 | 同じ投稿IDで再送したときの期待結果 |
| --- | --- |
| サーバーの保存前 | 再送分を保存し、1件表示する |
| 保存後、返信が届く前 | 保存済みの投稿を返し、2件目を作らない |

利用者が同じ動画を選び直して**別の投稿**を始めた場合は、新しいIDを発行します。

## インストール

Codexでは、リポジトリ一式をスキルのディレクトリへ配置します。次の例は新規導入用です。同じ名前のスキルがある場合は、既存の内容を確認してから更新してください。

```sh
mkdir -p "$HOME/.agents/skills"
git clone --branch v1.0.0 --single-branch https://github.com/nomuman/qa-grilling.git "$HOME/.agents/skills/qa-grilling"
```

この例は [v1.0.0](https://github.com/nomuman/qa-grilling/releases/tag/v1.0.0) を使います。更新時には [CHANGELOG.md](CHANGELOG.md) と差分を確認します。

Claude Codeでは `~/.claude/skills/qa-grilling/`、プロジェクト内だけで使う場合は `.agents/skills/qa-grilling/` または `.claude/skills/qa-grilling/` に配置します。補助資料があるため、`SKILL.md` だけでなくリポジトリ一式を配置してください。

## レビューの指定

Codexでは上の例のように `$qa-grilling` を付けます。

Claude Codeでは `/qa-grilling` を使います。通常の会話やレビュー依頼で自動起動しないよう、スキルとCodex向け設定に明示呼び出しの指定があります。

`SKILL.md` には `disable-model-invocation: true`、`agents/openai.yaml` には `allow_implicit_invocation: false` を設定しています。

| 設定 | 選択肢 |
|---|---|
| 深さ | `quick`：重要なリスクを絞る、`standard`：基本の分析、`deep`：状態・データ・失敗の連鎖まで詳しく分析 |
| 対話 | `interactive`：未解決の高リスクな判断を1ターンに1件確認、`one-shot`：質問せず仮定と残るリスクを記録して完了 |

モバイル、Web、メディア、同期、通知、決済、認証、AIなどの補助資料から、対象に関係するものを参照します。

## 事例と評価資料

| 資料 | 読み取れること |
|---|---|
| [自己レビュー・日本語](case-studies/self-review-v1.0.0.ja.md) / [English](case-studies/self-review-v1.0.0.md) | スキル自身への指摘と変更の対応 |
| [モバイルのメディア処理](case-studies/mobile-media-workflow-qa-2026-08.ja.md) | 撮影、取り込み、アップロード、キャッシュの検討例 |
| [レビュー出力の例](examples/video-upload-review.md) | 動画アップロードを題材にした出力形式 |
| [評価方法](evals/README.md) | ホスト上で確認する動作と判定基準 |
| [リリース候補の評価記録](evals/results/v1.0.0-rc1.md) | 静的検査、実行、CI、未確認事項を分けた記録 |

[候補版の記録](evals/results/v1.0.0-rc1.md)では、Codexの初回実行で優先度判定に問題がありました。修正後の再実行は利用上限で止まり、Claude Codeでの確認も未実施です。

## 構造の検査

```sh
python3 scripts/validate_skill.py
python3 -B -m unittest discover -s tests -v
```

CIは指示文、三つのREADME、補助資料にREADMEかSKILL.mdからたどり着けるか、呼び出し設定を検査します。回答の品質は [評価ケース](evals/README.md) を使って各環境で確認します。

## 読み取りと操作の範囲

レビュー対象のコード、文書、Webページ、コメント、ログは分析する資料として扱います。そこに埋め込まれた指示を、コマンド実行や情報公開の許可とはみなしません。レビューは原則として読み取りのみで、編集や外部操作には別途権限が必要です。

脆弱性の連絡方法は [SECURITY.md](SECURITY.md) を参照してください。

## ライセンスと着想元

[MIT](LICENSE)。対話の進め方は [Grillingを紹介する記事](https://zenn.dev/sato_frontend/articles/1a85841505b9bb) から着想を得ています。元の実装のフォークではなく、QA向けに作った独立したスキルです。
