---
paths:
  - "**/*.kt"
---

# テストの規約

- ViewModel の挙動を変更したら、対応するテストを同じ PR で追加・更新する。
- Repository / DataSource の挙動を変更したら、対応するテストを同じ PR で追加・更新する。
- モックのライブラリは使わず、手書きの Fake を注入する。`MainDispatcherRule` と、複数のモジュールで使う Fake は `:core:testing` に、1 つのモジュールだけで使う Fake はそのモジュールの `src/test/` に置く。
- 各テストに `// Arrange:`、`// Act:`、`// Assert:` のコメントを付け、コロンのあとに何を用意・実行・検証するかを書く。
- `uiState` を検証するテストでは、`backgroundScope` で `uiState` を購読しておく。`WhileSubscribed` で共有しているため、購読がないと `.value` が更新されない。
- Flow の値の並びは Turbine で、コルーチンは `kotlinx-coroutines-test` で検証する。
