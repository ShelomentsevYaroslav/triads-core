#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Triads Core CLI Entrypoint
Запуск расчёта триад из командной строки.
"""

import sys
import argparse
import logging
from pathlib import Path

from core.config import TriadParams
from core.pipeline import run_pipeline


def parse_args():
    parser = argparse.ArgumentParser(
        description="Triads Core — высокопроизводительный расчёт геодезических триад и фильтрация 3σ"
    )
    parser.add_argument(
        "input",
        nargs="?",
        default="test.xlsm",
        help="Путь к входному файлу (.xlsx, .xlsm, .csv). По умолчанию: test.xlsm",
    )
    parser.add_argument(
        "-o", "--output",
        default="triads_output.csv",
        help="Путь для сохранения результата (.csv). По умолчанию: triads_output.csv",
    )
    parser.add_argument(
        "--l-val",
        type=float,
        default=900.0,
        help="Пороговая длина базы триады L (в метрах). По умолчанию: 900.0",
    )
    parser.add_argument(
        "--kink",
        type=float,
        default=0.1,
        help="Максимальное отношение стрелы изгиба к базе (S/L). По умолчанию: 0.1",
    )
    parser.add_argument(
        "--ratio-min",
        type=float,
        default=0.8,
        help="Минимальное отношение плеч L1/L2. По умолчанию: 0.8",
    )
    parser.add_argument(
        "--ratio-max",
        type=float,
        default=1.25,
        help="Максимальное отношение плеч L1/L2. По умолчанию: 1.25",
    )
    parser.add_argument(
        "--dh-factor",
        type=float,
        default=400.0,
        help="Коэффициент порога превышения dH = L / factor. По умолчанию: 400.0",
    )
    parser.add_argument(
        "--knn",
        type=int,
        default=16,
        help="Количество kNN соседей для поиска в пространственном индексе. По умолчанию: 16",
    )
    parser.add_argument(
        "--units",
        choices=["auto", "m", "km"],
        default="auto",
        help="Единицы измерения координат X/Y: auto, m или km. По умолчанию: auto",
    )
    parser.add_argument(
        "--drop-rejected",
        action="store_true",
        help="Удалять отбракованные по 3σ триады из финального файла (по умолчанию сохраняются со статусом)",
    )
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Включить подробный вывод отладочных сообщений",
    )
    return parser.parse_args()


def main():
    args = parse_args()

    log_level = logging.DEBUG if args.verbose else logging.INFO
    logging.basicConfig(
        level=log_level,
        format="[%(asctime)s] [%(levelname)s] %(message)s",
        datefmt="%H:%M:%S",
    )

    input_path = Path(args.input)
    if not input_path.exists():
        logging.error(f"Файл не найден: {input_path}")
        sys.exit(1)

    params = TriadParams(
        L_value=args.l_val,
        L_op=1,  # <=
        kink_value=args.kink,
        kink_op=1,  # <=
        ratio_min=args.ratio_min,
        ratio_max=args.ratio_max,
        dh_factor=args.dh_factor,
        dh_op=2,  # >
        require_center_between=True,
        knn_neighbors=args.knn,
        max_local_candidates=args.knn,
        coordinate_units=args.units,
        drop_rejected=args.drop_rejected,
    )

    logging.info(f"Запуск Triads Core CLI | Вход: {args.input} -> Выход: {args.output}")
    try:
        count, stats = run_pipeline(
            input_path=str(args.input),
            output_path=str(args.output),
            params=params,
        )
        print("-" * 50)
        print(f"Расчёт успешно завершён!")
        print(f"Всего триад найдено: {count}")
        print(f"Всего строк сформировано: {stats['total']}")
        print(f"Валидных после отбраковки: {stats['valid']}")
        print(f"Удалено выбросов: {stats['removed']} ({stats['removed_percent']:.2f}%)")
        print(f"Результат сохранён в: {args.output}")
        print("-" * 50)
    except Exception as e:
        logging.exception(f"Ошибка при выполнении: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
