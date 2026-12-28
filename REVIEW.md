# レビューの指示

## Important にするもの

- クラッシュ、データの消失、誤った表示や状態遷移につながる不具合
- お気に入りの一覧が、Room、検索画面、お気に入り画面、Widget の間で食い違う変更
- Room のスキーマを、`Migration` なしで変える変更
- `CONTRIBUTING.md` の「モジュール構成ルール」にない向きの依存を足す変更
- ViewModel から画面への一度きりの通知を `Channel` や `SharedFlow` で送る変更（購読者がいない間の通知が失われるため、UI State に持たせる）

命名、書き方、リファクタリングの提案は、重くても Nit とする。

## 毎回確かめるもの

- ViewModel、Repository、DataSource の挙動を変えた PR に、対応するテストの変更がある
- `values/strings.xml` に文字列を足した PR で、`values-en/strings.xml` にも足している
- 不具合の指摘には、根拠になるコードの `file:line` を添える

## 指摘しないもの

- Spotless が決める書式
