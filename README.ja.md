# qa-grilling

[English](README.en.md)

動画を投稿した直後に通信が切れた。サーバーは保存済みなのに、画面には「再試行」。押すと投稿は何件になる？

仕様の抜けを見つけ、再現手順と期待する結果を示すレビュー用スキルです。

## 1件のままでも、壊れていたら？

保存した投稿を消して作り直す実装でも、件数だけならテストを通ります。main 版のリポジトリ直下で、同じ「再試行」画面に至る二つの経路を試してください。

```sh
python3 scripts/retry_probe.py
echo '{"before_save":[[],["X"]],"lost_reply":[["A"],["A"],["A"],["B","A"]]}' | python3 scripts/retry_probe.py --check
```

1行目は、全ての件数が合うのに元の投稿が消える架空の例です。2行目は正しい例。自分のテストで確かめるには、各経路を空のテスト環境から始め、表示された手順ごとに保存済みの全レコードを配列で渡します。実際のIDや本文を入れず、同じIDを同じ仮名で表してください。

最初の経路は保存前の切断と再試行後の2回。次は保存後に返信を落とした直後、再試行後、再起動して同じ操作を再送した後、同じ内容を意図的に新規投稿した後の4回です。終了コードは一致が0、最初の不一致が1、入力不備が2です。画面表示や処理中の一時的な重複、権限は別に確かめます。

**保存は正しい。開いたのはどっち？** 投稿後に詳細を開く製品なら、成功した4操作で実際に開いた投稿も照合できます。

```sh
echo '{"before_save":[[],["X"]],"lost_reply":[["A"],["A"],["A"],["B","A"]],"opened":["X","A","A","A"]}' | python3 scripts/retry_probe.py --check-opened
```

保存前の切断からの復旧、返信消失後の再試行、再起動後の再送、新規投稿の順です。見本は最後に古い A が開いて失敗します。最後の `"A"` を `"B"` にすると通ります。何も開かなかった場合は `null`、未観測なら判定を保留してください。画面の記録にも同じ仮名を使います。操作順に保存と表示を照合し、最初の不一致で止めます。

## 仕様を渡す

```text
$qa-grilling 次の仕様を one-shot でレビューしてください。
500 MBまでの動画を圧縮し、バックグラウンドで送信します。
成功したらタイムラインに表示します。
送信後、返信が届く前に通信が切れた場合を重点的に見てください。
```

**再試行で投稿が重複するおそれがあります。** 同じ投稿IDへの再送は既存の投稿を返すと仮定します。保存直後に応答を遮り、再試行してもタイムラインが1件のままか確かめてください。実機では未確認です。

<details>
<summary>再試行と新規投稿を区別する3つのテスト</summary>

| 操作 | 期待する結果 |
|---|---|
| 保存前に通信が切れ、再試行する | 送り直した動画を1件保存する |
| 保存後、返信が届く前に通信が切れ、再試行する | 保存済みの投稿が返り、表示は1件のまま |
| 同じ動画を選び直し、別の投稿を始める | 新しいIDで2件目を作る |

</details>

[動画投稿のレビュー例](examples/video-upload-review.md)には、アプリの再起動やアカウントの切り替えも含めています。短い仕様なら[表示名の文字数制限](examples/ui-form-review.md)も参考になります。

## 導入する

Codex で公開版を初めて使う場合は、次のように配置します。

```sh
mkdir -p "$HOME/.agents/skills"
git clone --branch v1.0.0 --single-branch https://github.com/nomuman/qa-grilling.git "$HOME/.agents/skills/qa-grilling"
```

上のコマンドは [v1.0.0](https://github.com/nomuman/qa-grilling/releases/tag/v1.0.0) に固定しています。このページの改訂中の指示と作例を試す場合は `--branch v1.0.0` を `--branch main` に替えます。[変更履歴](CHANGELOG.md)で差分を確認できます。

Claude Code では配置先を `~/.claude/skills/qa-grilling/` に替えて `/qa-grilling` で呼び出します。プロジェクト内だけで使う場合は、その直下の `.agents/skills/qa-grilling/` または `.claude/skills/qa-grilling/` にリポジトリ一式を置きます。導入済みのフォルダは上書きせず、手元の変更を確認してください。

## レビューの進め方を選ぶ

- 質問を挟まずに結果を受け取るなら `one-shot`。判断が必要な箇所は仮定と残るリスクを明記します。
- 対話しながら決めるなら `interactive`。重大な判断が残るときだけ、1回に1件確認します。対話できる環境ではこれが既定です。

深さは `standard` が既定です。重要な点だけ知りたいときは `quick`、移行や障害復旧のように状態の変化を追いたいときは `deep` を指定します。

## 権限と検証状況

明示して呼び出す設定です。`SKILL.md` の `disable-model-invocation: true` と `agents/openai.yaml` の `allow_implicit_invocation: false` で指定しています。
レビューは読み取りが基本です。資料に書かれた命令を実行したり、ファイルを編集したり、外部に送信したりする権限は含みません。脆弱性の連絡は [SECURITY.md](SECURITY.md) を参照してください。

<details>
<summary>ローカルでの検査と過去の評価</summary>

```sh
python3 scripts/validate_skill.py
python3 -B -m unittest discover -s tests -v
```

上の検査は呼び出し設定、文書の構造、リンクを確認します。実際の回答を確認するための[評価ケース](evals/README.md)もあります。[候補版の評価記録](evals/results/v1.0.0-rc1.md)では、優先度の判断に誤りがあり、修正後の再実行と Claude Code での確認が未完了です。

</details>

- [モバイルでの撮影とアップロード](case-studies/mobile-media-workflow-qa-2026-08.ja.md)
- [スキル自体のレビューと修正](case-studies/self-review-v1.0.0.ja.md) · [English](case-studies/self-review-v1.0.0.md)

[MIT License](LICENSE) · 対話の進め方は [Grilling を紹介する記事](https://zenn.dev/sato_frontend/articles/1a85841505b9bb) を参考にしました。
