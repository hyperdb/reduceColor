# ReduceColor

指定したディレクトリ内の画像を減色して保存するツールです。
開発時に`uv` コマンドを使用しているため、ドキュメント上`uv`が前提のようになっていますが、Python スクリプトとしても実行可能です。

初期実装は自力で行って動作を確認した後に GitGub Copilot によるリファクタリングを行っています。ソースコードへのコメント追記や並列処理はその際に追加されたものです。

## 使い方

```bash
$ uv run reducecolor <inDir> <outDir> [--colors <色数>] [--workers <並列数>]
```

## 環境構築

```bash
$ uv init --app
$ uv add --link-mode=copy ruff
$ uv add --link-mode=copy pillow
```

当初 cv2 で実装したのですが自分の実装が悪いのかとても遅かったので Pillow を使用することにしました。その時の cv2 の実装は`main_cv2.py`にあります。なお、cv2 版を使用する場合は pillow のインストールの代わりに cv2 をインストールしてください。

```bash
$ uv add --link-mode=copy opencv-python
```

## ライセンス

MIT License
