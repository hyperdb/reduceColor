import argparse
import glob
import os

import cv2
import numpy as np


def getFilesInDir(directory: str):
    target_images = []

    files = glob.glob(f"{directory}/*")

    for f in files:
        basename = os.path.basename(f)
        fname, ext = os.path.splitext(basename)
        if ext.lower() not in [".png", ".jpg", ".jpeg", ".bmp"]:
            continue
        target_images.append(f)

    return target_images


def createSavePath(output_dir: str, input_path: str):
    basename = os.path.basename(input_path)
    fname, ext = os.path.splitext(basename)

    if ext.lower() != ".png":
        basename = fname + ".png"

    return os.path.join(output_dir, basename)


def reduce_colors(image_path: str, num_colors: int):
    img = cv2.imread(image_path)

    # 次元数を1落とす
    Z = img.reshape((-1, 3))

    # float32型に変換
    Z = np.float32(Z)

    # 基準の定義
    criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 10, 1.0)

    # K-means法で減色
    ret, label, center = cv2.kmeans(
        Z, num_colors, None, criteria, 10, cv2.KMEANS_RANDOM_CENTERS
    )

    # UINT8に変換
    center = np.uint8(center)
    res = center[label.flatten()]

    # 配列の次元数と入力画像と同じに戻す
    return res.reshape((img.shape))


def main(inDur: str, outDir: str, colors: int):
    image_files = getFilesInDir(inDur)
    for img_path in image_files:
        print(f"Processing image: {img_path}")
        reduced_img = reduce_colors(img_path, colors)
        cv2.imwrite(createSavePath(outDir, img_path), reduced_img)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="画像の減色処理を行います。")
    parser.add_argument("inDir", help="処理対象のディレクトリ")
    parser.add_argument("outDir", help="出力先のディレクトリ")
    parser.add_argument("--colors", "-c", help="使用する色数", type=int, default=256)

    args = parser.parse_args()

    main(args.inDir, args.outDir, args.colors)
