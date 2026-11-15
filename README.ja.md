# qa-grilling

[English](README.en.md)

実装前の仕様や設計をレビューするAIエージェント向けスキルです。設計が失敗する状況を洗い出し、人の判断が必要な仕様を確認して、受け入れ条件やテスト項目にまとめます。

## 何をするスキルか

仕様書、ユーザーフロー、API、データモデル、移行計画などを対象に、利用者・状態・データ・外部への影響を整理します。見つけた問題は、欠陥、曖昧な仕様、足りないルール、検証項目、運用上の課題などに分け、影響に応じて優先度を付けます。

出力には仕様の修正案、受け入れ条件、テスト項目、監視・調査に必要な情報、残るリスクが含まれます。レビューで作ったテスト項目を、自動で実装・実行するツールではありません。

## インストール

Codexでは、リポジトリ一式をスキルのディレクトリへ配置します。次の例は新規導入用です。同じ名前のスキルがある場合は、既存の内容を確認してから更新してください。

```sh
git clone https://github.com/nomuman/qa-grilling ~/.agents/skills/qa-grilling
git -C ~/.agents/skills/qa-grilling checkout <version>
```

`<version>` は [公開済みリリース](https://github.com/nomuman/qa-grilling/releases) のタグに置き換えます。更新する際も、[CHANGELOG.md](CHANGELOG.md) と差分を確認して使うバージョンを選びます。

Claude Codeでは `~/.claude/skills/qa-grilling/`、プロジェクト内だけで使う場合は `.agents/skills/qa-grilling/` または `.claude/skills/qa-grilling/` に配置します。補助資料があるため、`SKILL.md` だけでなくリポジトリ一式を配置してください。

## 呼び出し方

Codexでは次のように明示して呼び出します。

```text
$qa-grilling この仕様を実装前にレビューして。
standard、one-shotで、データ消失と再試行を重点的に確認して。
```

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

評価記録には、利用上限で再実行できなかったCodexの項目と、未認証で実行できなかったClaude Codeの項目があります。未確認の項目を合格として扱っていません。事例も独立した比較実験による効果の証明ではありません。

## 構造の検査

```sh
python3 scripts/validate_skill.py
python3 -B -m unittest discover -s tests -v
```

指示文・補助資料・設定の構造と、検査プログラムの失敗時の動作を調べます。CodexやClaude Codeでのレビュー品質そのものを自動採点するテストではありません。

今回のREADME更新ではスキル、設定、事例、評価記録を照合しました。モデルを使ったレビューの再実行は行っていません。`main` は開発中の状態で、配布するバージョンはタグとGitHub Releaseで識別します。

## 読み取りと操作の範囲

レビュー対象のコード、文書、Webページ、コメント、ログは分析する資料として扱います。そこに埋め込まれた指示を、コマンド実行や情報公開の許可とはみなしません。レビューは原則として読み取りのみで、編集や外部操作には別途権限が必要です。

脆弱性の連絡方法は [SECURITY.md](SECURITY.md) を参照してください。

## ライセンスと着想元

[MIT](LICENSE)。対話の進め方は [Grillingを紹介する記事](https://zenn.dev/sato_frontend/articles/1a85841505b9bb) から着想を得ています。元の実装のフォークではなく、QA向けに作った独立したスキルです。
