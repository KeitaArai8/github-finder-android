# Contributing to GitHubFinder (Android)

本プロジェクトへのコントリビューションに興味を持っていただきありがとうございます。このドキュメントは、Issue 報告・PR 送付時のガイドラインをまとめたものです。

## 前提

本リポジトリは **学習・教育目的のサンプルアプリ** です。2026 年時点の Android デファクトスタンダード（Jetpack Compose + ViewModel + StateFlow + Hilt + Room + Material 3 + Glance Widget）に準拠した、[Now in Android](https://github.com/android/nowinandroid) 相当のリファレンス実装を目指しています。

本質的なアーキテクチャ（UDF / SSOT / 単一状態集約 / モジュール依存方向）を逸脱する大規模な変更は、Discussion で事前に方向性を合意してから PR をお願いします。

## セットアップ

1. Android Studio（最新安定版）をインストール
2. リポジトリをフォーク & クローン
3. Android Studio でクローンしたフォルダ（`github-finder-android/`）を開く
4. Gradle Sync を実行
5. エミュレータ / 実機を選んで Run

### 識別子の置換

フォーク直後はそのままビルドできますが、リリース前は [README](./README.md#フォーク時の識別子置換) の手順で自身の `applicationId` / `namespace` / `package` に置換してください。

## ブランチ命名

| 用途 | 命名 | 例 |
|---|---|---|
| 新機能 | `feature/<short-name>` | `feature/dark-mode-toggle` |
| バグ修正 | `fix/<issue-id>-<short-name>` | `fix/123-favorite-state` |
| ドキュメント | `docs/<short-name>` | `docs/widget-setup` |
| リファクタ | `refactor/<short-name>` | `refactor/search-viewmodel-split` |

## コミットメッセージ

[Conventional Commits](https://www.conventionalcommits.org/) に従ってください。

```
<type>: <subject>

[optional body]

[optional footer]
```

### type の例

- `feat`: 新機能
- `fix`: バグ修正
- `docs`: ドキュメントのみ
- `style`: コード整形（挙動変更なし）
- `refactor`: リファクタリング
- `test`: テスト追加・修正
- `chore`: その他（依存更新、CI 設定等）

### 例

```
feat: お気に入りの一括選択削除機能を追加

FavoriteViewModel に編集モード state を追加し、選択中のアイテムを
まとめて削除できるようにした。AlertDialog で誤操作を防止。

Closes #42
```

## コードスタイル

- **Kotlin 公式コーディング規約** に準拠
- `./gradlew lint` で新規 warning を発生させない
- 整形は Spotless + ktlint（`.editorconfig`）が決める。コミット前に `./gradlew spotlessApply` を実行し、CI は `./gradlew spotlessCheck` で検査する
- ネストを深くせず、早期 return を優先
- **Composable 内でビジネスロジックを書かない**（Stateless Composable 原則）
- 各 Screen の状態は **単一 `sealed interface UiState`** に集約

詳細は既存コードのパターンを参考にしてください。

## モジュール構成ルール

新規ファイル追加時は以下の依存方向を守ってください:

```
:app → :feature:{search, favorite, settings, widget, tutorial}, :core:{data, designsystem}
:feature:{search, favorite, settings, tutorial} → :core:{model, designsystem, ui}   （feature 用 Convention Plugin が全 feature に付与）
:feature:{search, favorite, tutorial} → :core:data
:feature:widget → :core:{model, data}   （Convention Plugin は library + hilt のみで、Glance の @Composable 用に Compose Compiler plugin を直接適用する。:core:designsystem / :core:ui には依存しない）
:core:data → :core:{common, model, network, database, datastore}   （:core:common は api で公開）
:core:{network, database} → :core:model
:core:ui → :core:{model, designsystem}   （どちらも api で公開）
:core:designsystem → （プロジェクトモジュールへの依存なし。Hilt も使わない）
:core:testing → :core:{model, data, database, network}   （テスト専用。各モジュールは testImplementation でのみ参照）
```

- `:feature:*` 間は**相互参照しない**
- Kotlin ソースは各モジュールの `src/main/kotlin`（テストは `src/test/kotlin` / `src/androidTest/kotlin`）に置く
- `:core:designsystem` は `:core:model` に依存しない。モデル型を描画するコンポーネントと UI 補助（`UiText` / `BrowserLauncher` 等）は `:core:ui` に置く
- `:core:model` は **純粋なドメインモデル**（`GitHubRepo` / `Favorite` / `SearchResult`）と共有型のみ。Android 依存を持たない Kotlin/JVM モジュール（`android.*` / `androidx.*` を import しない。Room / Retrofit 依存も持ち込まない）
- `:core:common` は `@Dispatcher` と `@ApplicationScope`（アプリ寿命の CoroutineScope）の置き場。他の `:core` モジュールには依存しない
- `:core:datastore` は DataStore のデータソース（検索履歴・チュートリアル表示済みフラグ）を置く。参照してよいのは `:core:data` の Repository だけで、ViewModel などの State holder は `SearchHistoryRepository` / `TutorialRepository` / `NetworkStatusRepository` を使う（データソースを直接注入しない）
- チュートリアルの画面・コーチマークの描画・ステップ管理（`TutorialScreen` / `CoachMarkManager` 等）と、その文言（モック画面のタブ名を含む）は `:feature:tutorial` に置く。表示済みフラグは `TutorialRepository` 経由で読み書きする
- `:core:designsystem` は他のプロジェクトモジュールに依存しない。アプリ固有のロジックや永続化を持つ型は置かない

## テスト

ViewModel と Data 層（Repository / DataSource）の挙動を変更する PR には、対応するテストの追加・更新が必要です。書き方は [.claude/rules/testing.md](./.claude/rules/testing.md) にまとめています。

### テスト実行

```bash
./gradlew test                             # 全 unit test
./gradlew :feature:search:test             # 特定モジュールのみ
./gradlew :feature:search:connectedAndroidTest  # Compose UI Tests（要エミュ）
```

## Preview の追加

新規 Composable を追加する場合、可能な限り `@Preview` を追加してください。stateful な Screen は内部の stateless Composable（`RowContent` 等）に対して Preview を作成するのが推奨パターンです。

## Claude Code を使う

構成と日々の流れは、iOS（TCA 版）の [Claude Code の使い方](https://github.com/KeitaArai8/github-finder-ios-tca/blob/main/docs/claude-code.md) を参照してください。アプリの動作は `verify` スキルで確かめます。

## PR の送付

1. フォークしたリポジトリに push
2. 元リポジトリへ Pull Request を作成
3. PR テンプレートに従って内容を記述
4. CI (Spotless, Test, Lint & Assemble) が緑になることを確認
5. レビューコメントに対応

### マージ基準

- CI 緑
- メンテナーの確認
- コンフリクトなし
- PR テンプレートのチェックリストを全てクリア

## 多言語対応

ハードコードされた文字列を追加しないでください。必ず各モジュールの `res/values/strings.xml` に追加し、英語訳を `res/values-en/strings.xml` にも追加してください。

## セキュリティ脆弱性

公開 Issue は作成せず、[SECURITY.md](./SECURITY.md) の手順で報告してください。

## 行動規範

コントリビューター全員が [Code of Conduct](./CODE_OF_CONDUCT.md) を遵守してください。

## ライセンス

コントリビュートされたコードは [MIT License](./LICENSE) で公開されることに同意したものとみなします。
