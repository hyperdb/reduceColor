import argparse
import glob
import os
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import List, Optional

from PIL import Image


def get_files_in_dir(directory: str) -> List[str]:
    """
    指定されたディレクトリから画像ファイルを取得する。

    Args:
        directory: 検索対象のディレクトリパス

    Returns:
        画像ファイルのパスリスト

    Raises:
        ValueError: ディレクトリが存在しない場合
    """
    if not os.path.isdir(directory):
        raise ValueError(f"ディレクトリが存在しません: {directory}")

    target_images = []
    supported_extensions = {".png", ".jpg", ".jpeg", ".bmp", ".gif", ".tiff", ".webp"}

    try:
        files = glob.glob(os.path.join(directory, "*"))
    except Exception as e:
        raise RuntimeError(f"ディレクトリの読み込みに失敗しました: {e}")

    for f in files:
        if not os.path.isfile(f):
            continue

        basename = os.path.basename(f)
        _, ext = os.path.splitext(basename)
        if ext.lower() in supported_extensions:
            target_images.append(f)

    return target_images


def create_save_path(output_dir: str, input_path: str) -> str:
    """
    出力ファイルのパスを生成する。

    Args:
        output_dir: 出力ディレクトリ
        input_path: 入力ファイルパス

    Returns:
        出力ファイルパス
    """
    basename = os.path.basename(input_path)
    fname, ext = os.path.splitext(basename)

    # PNG形式で統一して保存
    if ext.lower() != ".png":
        basename = fname + ".png"

    return os.path.join(output_dir, basename)


def reduce_colors(image_path: str, num_colors: int) -> Optional[Image.Image]:
    """
    画像の減色処理を行う。

    Args:
        image_path: 画像ファイルパス
        num_colors: 色数

    Returns:
        減色処理後の画像、失敗時はNone
    """
    try:
        with Image.open(image_path) as img:
            # RGBAモードの場合はRGBに変換
            if img.mode in ("RGBA", "LA"):
                # 透明部分を白で塗りつぶし
                background = Image.new("RGB", img.size, (255, 255, 255))
                if img.mode == "RGBA":
                    background.paste(img, mask=img.split()[-1])
                else:
                    background.paste(img, mask=img.split()[-1])
                img = background
            elif img.mode != "RGB":
                img = img.convert("RGB")

            # 減色処理
            quantized_img = img.quantize(
                colors=num_colors, method=Image.Quantize.MEDIANCUT
            )
            # RGBモードに戻す
            return quantized_img.convert("RGB")

    except Exception as e:
        print(f"エラー: 画像の処理に失敗しました ({image_path}): {e}")
        return None


def process_single_image(img_path: str, output_dir: str, colors: int) -> bool:
    """
    単一画像の処理を行う。

    Args:
        img_path: 画像ファイルパス
        output_dir: 出力ディレクトリ
        colors: 色数

    Returns:
        処理成功時True、失敗時False
    """
    try:
        print(f"Processing image: {img_path}")
        reduced_img = reduce_colors(img_path, colors)

        if reduced_img is None:
            return False

        output_path = create_save_path(output_dir, img_path)
        reduced_img.save(output_path, optimize=True)
        print(f"Saved: {output_path}")
        return True

    except Exception as e:
        print(f"エラー: 画像の保存に失敗しました ({img_path}): {e}")
        return False


def validate_arguments(in_dir: str, out_dir: str, colors: int) -> None:
    """
    引数の妥当性を検証する。

    Args:
        in_dir: 入力ディレクトリ
        out_dir: 出力ディレクトリ
        colors: 色数

    Raises:
        ValueError: 引数が無効な場合
    """
    if not os.path.isdir(in_dir):
        raise ValueError(f"入力ディレクトリが存在しません: {in_dir}")

    if colors < 2 or colors > 256:
        raise ValueError(f"色数は2から256の間で指定してください: {colors}")

    # 出力ディレクトリが存在しない場合は作成
    try:
        Path(out_dir).mkdir(parents=True, exist_ok=True)
    except Exception as e:
        raise ValueError(f"出力ディレクトリの作成に失敗しました: {e}")


def main(in_dir: str, out_dir: str, colors: int, max_workers: int = 4) -> None:
    """
    メイン処理。

    Args:
        in_dir: 入力ディレクトリ
        out_dir: 出力ディレクトリ
        colors: 色数
        max_workers: 並列処理の最大スレッド数
    """
    try:
        # 引数の検証
        validate_arguments(in_dir, out_dir, colors)

        # 画像ファイルの取得
        image_files = get_files_in_dir(in_dir)

        if not image_files:
            print("処理対象の画像ファイルが見つかりませんでした。")
            return

        print(f"{len(image_files)}個のファイルを処理します。")

        # 並列処理で画像を処理
        successful_count = 0
        failed_count = 0

        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            # 全ての処理をサブミット
            future_to_path = {
                executor.submit(
                    process_single_image, img_path, out_dir, colors
                ): img_path
                for img_path in image_files
            }

            # 結果を収集
            for future in as_completed(future_to_path):
                if future.result():
                    successful_count += 1
                else:
                    failed_count += 1

        print(f"\n処理完了: 成功 {successful_count}件, 失敗 {failed_count}件")

    except Exception as e:
        print(f"エラー: {e}")
        sys.exit(1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="画像の減色処理を行います。",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("inDir", help="処理対象のディレクトリ")
    parser.add_argument("outDir", help="出力先のディレクトリ")
    parser.add_argument(
        "--colors",
        "-c",
        help="使用する色数 (2-256)",
        type=int,
        default=256,
        metavar="N",
    )
    parser.add_argument(
        "--workers", "-w", help="並列処理のスレッド数", type=int, default=4, metavar="N"
    )

    args = parser.parse_args()

    main(args.inDir, args.outDir, args.colors, args.workers)
