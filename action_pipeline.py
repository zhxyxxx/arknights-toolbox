"""Count story text in a checked-out ArknightsGameData repository."""

import argparse
import glob
import json
from pathlib import Path

from utils.story import count_words_in_file


def parse_args():
    parser = argparse.ArgumentParser(description="Count characters in Arknights story files.")
    parser.add_argument("--data-dir", type=Path, default=Path("target-data"),
                        help="Path to the checked-out ArknightsGameData repository")
    parser.add_argument("--activity-name", required=True, help="Activity name or main chapter name")
    parser.add_argument("--activity-type", choices=("main", "act_ss", "act_om"), required=True)
    parser.add_argument("--activity-id", default="", help="Optional activity ID fallback")
    return parser.parse_args()


def main():
    args = parse_args()
    game_data = args.data_dir / "zh_CN" / "gamedata"

    if args.activity_type == "main":
        chapter = int(args.activity_name.split("_", 1)[0])
        pattern = game_data / "story" / "obt" / "main" / f"*_{chapter:02}-*.txt"
        files = [Path(path) for path in glob.glob(str(pattern))]
    else:
        activity_table = game_data / "excel" / "activity_table.json"
        with activity_table.open(encoding="utf-8") as f:
            activity_data = json.load(f)

        name_to_id = {
            info["name"]: activity_id
            for activity_id, info in activity_data["basicInfo"].items()
            if "name" in info
        }
        activity_id = name_to_id.get(args.activity_name, args.activity_id)
        if not activity_id:
            raise ValueError(f"活動名 '{args.activity_name}' が見つかりません。--activity-id を指定してください")

        pattern = game_data / "story" / "activities" / activity_id / "*.txt"
        files = [
            Path(path) for path in glob.glob(str(pattern))
            if "entry" not in Path(path).name and "guide" not in Path(path).name
        ]

    if not files:
        raise FileNotFoundError(f"対象のストーリーファイルが見つかりません: {pattern}")

    total = sum(count_words_in_file(str(path)) for path in files)
    print(f"活動: {args.activity_name}")
    print(f"種類: {args.activity_type}")
    print(f"対象ファイル数: {len(files)}")
    print(f"合計文字数: {total}")


if __name__ == "__main__":
    main()
