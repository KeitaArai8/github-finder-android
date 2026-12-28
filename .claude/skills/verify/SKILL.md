---
name: verify
description: GitHubFinder (Android) を専用エミュレータでビルド・起動し、変更した画面を実際に操作して動作を確かめる。gradlew や adb を直接実行する代わりに使うと、エミュレータの用意、英語表示、データの初期化、文言を指定したタップの手段まで済んだ状態で確認を始められる。Composable・ViewModel・Data 層のコードを変更したあと、コミットや完了報告の前に使う。「動作確認して」「アプリを動かして」「スクショを撮って」と頼まれたときにも使う。ドキュメントや CI 設定だけの変更では使わない。
---

# /verify — 変更をアプリで確かめる

変更した画面を操作し、期待どおりの表示になったことを見てから報告する。ビルドとテストが通っても、表示や操作の不具合は残ることがあるため。

以下のコマンドはリポジトリ直下で、次の変数を設定してから実行する。

```bash
export ANDROID_HOME="${ANDROID_HOME:-$HOME/Library/Android/sdk}"
export PATH="$ANDROID_HOME/platform-tools:$PATH"
AVD=GitHubFinder_Verify
SERIAL=emulator-5580
APP=com.example.githubfinder
```

## 1. エミュレータを起動する

```bash
"$ANDROID_HOME/emulator/emulator" -list-avds | grep -qx "$AVD" || echo no \
  | "$ANDROID_HOME/cmdline-tools/latest/bin/avdmanager" create avd -n "$AVD" -d pixel_9 \
      -k "system-images;android-35;google_apis;arm64-v8a"

if ! adb -s "$SERIAL" get-state >/dev/null 2>&1; then
  nohup "$ANDROID_HOME/emulator/emulator" -avd "$AVD" -port "${SERIAL#emulator-}" \
    -no-window -no-audio -no-snapshot </dev/null >/dev/null 2>&1 &
fi
for _ in $(seq 60); do
  [ "$(adb -s "$SERIAL" shell getprop sys.boot_completed 2>/dev/null | tr -d '\r')" = 1 ] && break
  sleep 2
done
adb -s "$SERIAL" emu avd name
```

`GitHubFinder_Verify` と出たら、次へ進む。

- **別の名前が出た**: ほかのエミュレータが同じポートを使っている。そのまま進めるとそちらのアプリのデータを消すため、`SERIAL` を空いている偶数のポート（`emulator-5582` など）に変えてやり直す。
- **エラーになった**: 起動できていない。`avdmanager` がシステムイメージを見つけられないときは、`sdkmanager "system-images;android-35;google_apis;arm64-v8a"` で入れるよう、ユーザーに頼む。
- **専用エミュレータだけを使う**: ほかのエミュレータや実機には、別のアプリやデータが入っていることがある。複数の端末がつながっていても取り違えないように、`adb` には必ず `-s "$SERIAL"` を付ける。
- 画面を見ながら確かめるときは `-no-window` を外す。

## 2. ビルドして起動する

```bash
./gradlew :app:assembleDebug -q --console=plain \
  && adb -s "$SERIAL" install -r app/build/outputs/apk/debug/app-debug.apk \
  && adb -s "$SERIAL" shell pm clear "$APP" \
  && adb -s "$SERIAL" shell cmd locale set-app-locales "$APP" --locales en \
  && adb -s "$SERIAL" shell am start -W -n "$APP/.MainActivity"
```

- **`pm clear`**: 前回のお気に入り、検索履歴、チュートリアルの表示済みの記録を消す。残っていると、下の表の操作の結果が変わる。
- **`set-app-locales`**: アプリを英語で表示する。日本語で表示すると、キーボードもかな入力になり、入力した英字の検索語が変換される。日本語の文言や表示を変更したときは、英語で操作を確かめたあと、`--locales ja` に変えて表示を見る。

## 3. 画面を操作する

```bash
python3 .claude/skills/verify/ui.py "$SERIAL"             # 画面の文言と座標を一覧にする
python3 .claude/skills/verify/ui.py "$SERIAL" "Skip"      # 文言が一致する要素をタップする
adb -s "$SERIAL" shell input text "nowinandroid"          # 入力欄に英数字を入力する
adb -s "$SERIAL" shell input keyevent KEYCODE_BACK        # 戻る、キーボードを閉じる
adb -s "$SERIAL" exec-out screencap -p > <保存先>         # スクリーンショットを撮る
```

変更に関係する行と、その操作で影響を受ける画面を確かめる。変更した画面や状態が表にないときは、そこへ行き着く操作と期待する表示を先に決めてから確かめる。

| 画面 | 操作 | 期待する表示 |
|---|---|---|
| チュートリアル | `Skip` をタップ | 検索画面。`Search`、`Favorites`、`Settings` のタブがある |
| 検索 | `nowinandroid` と入力 | `android/nowinandroid` を含む一覧 |
| 検索 | 一覧の先頭の `Add to favorites` をタップ | `Remove from favorites` に変わる |
| お気に入り | `Favorites` タブを開く | 追加したリポジトリと、その言語のフィルタ |
| お気に入り | 行を左へスワイプし、`Undo` をタップ | 行が消えて `Deleted “…”` が出たあと、元に戻る |
| 検索 | `Search` タブに戻り、`Clear` をタップ | `Recent searches` に検索語が残る |
| 設定 | `Settings` タブを開く | `Privacy Policy`、`Terms of Service`、`Version` |

- チュートリアルを閉じた直後は、検索欄がすでに入力状態になっている。
- 同じ文言の要素が複数あると、`ui.py` はタップせずに座標を表示する。目当ての座標を選び、`adb -s "$SERIAL" shell input tap <x> <y>` でタップする。
- 行のスワイプは `adb -s "$SERIAL" shell input swipe 900 <y> 100 <y> 250`。`Undo` は数秒で消えるため、スワイプと `Undo` のタップは 1 回のコマンドで続けて実行する。
- キーボードが閉じているときに `KEYCODE_BACK` を送ると、アプリが閉じる。
- GitHub API は認証なしで、検索は 1 分に 10 回まで。エラー表示が出たら、1 分待ってからやり直す。
- スクリーンショットはリポジトリの外に保存する。
- ホーム画面の Widget を変更したときは、ランチャーの Widget 一覧から追加して確かめる。この表の操作では表示されない。

## 4. ユニットテストを実行する

```bash
./gradlew test -q --console=plain; STATUS=$?
python3 - <<'PY'
import glob
import xml.etree.ElementTree as ET

suites = [ET.parse(path).getroot() for path in glob.glob("**/build/test-results/**/TEST-*.xml", recursive=True)]
print({key: sum(int(suite.get(key)) for suite in suites) for key in ("tests", "failures", "errors", "skipped")})
PY
(exit $STATUS)
```

`-q` を付けると件数が出ないため、件数は結果の XML から数える。`tests` が 1 以上で、`failures` と `errors` が 0 なら合格とする。

## 5. 報告する

- 操作した画面と、見えた結果
- テストの結果
- 確かめていないこと（なければ「なし」）

最後に `adb -s "$SERIAL" emu kill` で専用エミュレータを終了し、`git status -s` で意図しない変更が残っていないことを確かめる。
