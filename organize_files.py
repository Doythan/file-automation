# -*- coding: utf-8 -*-
"""
파일 작업 자동화: 폴더 정리, 파일명 변경, 분류

실무 시나리오:
- 매달 고객사에서 받은 파일들이 무질서하게 쌓임
- 파일명이 일관성 없음 (띄어쓰기, 특수문자 섞여있음)
- 날짜별, 타입별로 자동으로 정리하고 싶음
"""

import os
import shutil
import time
import re
from pathlib import Path
from datetime import datetime
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

# 이 파일이 있는 폴더의 부모 폴더 (python_lab)
SCRIPT_DIR = Path(__file__).parent.parent

class FileOrganizer:
    def __init__(self, source_folder, target_folder='organized_files'):
        self.source_folder = Path(source_folder)
        self.target_folder = Path(target_folder)

    def create_sample_files(self):
        """테스트용 샘플 파일 생성"""
        self.source_folder.mkdir(exist_ok=True)

        sample_files = [
            '계약서_2026-01.docx',
            '계약서_2026-02.pdf',
            '보고서 2026 01월.xlsx',
            '보고서 2026 02월.xlsx',
            'Invoice_2026_01_abc.pdf',
            'Invoice_2026_02_xyz.pdf',
            '회의록_2026-01-15.docx',
            '회의록_2026-02-20.docx'
        ]

        for filename in sample_files:
            filepath = self.source_folder / filename
            filepath.touch()  # 빈 파일 생성

        print(f"Created {len(sample_files)} sample files in {self.source_folder}")

    def get_file_type(self, filename):
        """파일 확장자로 타입 분류"""
        extension = filename.split('.')[-1].lower()

        file_types = {
            'pdf': 'PDF Files',
            'docx': 'Documents',
            'doc': 'Documents',
            'xlsx': 'Spreadsheets',
            'xls': 'Spreadsheets'
        }

        return file_types.get(extension, 'Others')

    def get_year_month(self, filename):
        """파일명에서 연월 추출 (모든 연도 지원: 2025-08, 2026_03, 20240515 등)"""
        # 패턴 1: YYYY[-_\s]MM 형식 (예: 2025-08, 2026_03, 2024 12)
        match = re.search(r'(\d{4})[-_\s](\d{1,2})', filename)
        if match:
            year = match.group(1)
            month = match.group(2).zfill(2)  # 3 -> 03
            return f"{year}-{month}"

        # 패턴 2: YYYYMMDD 형식 (예: 20240515 → 2024-05)
        match = re.search(r'(\d{4})(\d{2})\d{2}', filename)
        if match:
            year = match.group(1)
            month = match.group(2)
            month_int = int(month)
            # 월이 유효한 범위인지 확인 (01-12)
            if 1 <= month_int <= 12:
                return f"{year}-{month}"

        return 'Unknown'

    def organize(self, by_type=True, by_date=True, cleanup_source=False):
        """
        파일을 분류해서 정리

        Args:
            by_type: 파일 타입별로 분류할지 여부
            by_date: 연월별로 분류할지 여부
            cleanup_source: 원본 폴더 정리할지 여부
        """

        self.target_folder.mkdir(exist_ok=True)

        files = list(self.source_folder.glob('*.*'))
        organized_count = 0

        for source_file in files:
            try:
                # 1. 대상 폴더 경로 생성
                target_path = self.target_folder

                if by_type:
                    file_type = self.get_file_type(source_file.name)
                    target_path = target_path / file_type

                if by_date:
                    year_month = self.get_year_month(source_file.name)
                    target_path = target_path / year_month

                target_path.mkdir(parents=True, exist_ok=True)

                # 2. 파일 복사
                dest_file = target_path / source_file.name
                shutil.copy2(source_file, dest_file)

                print(f"Organized: {source_file.name}")
                print(f"  -> {dest_file.relative_to(self.target_folder)}")
                organized_count += 1

                # 3. 원본 파일 삭제 (옵션)
                if cleanup_source:
                    source_file.unlink()

            except Exception as e:
                print(f"Error organizing {source_file.name}: {e}")

        print(f"\n[DONE] Organized {organized_count} files")
        print(f"Output folder: {self.target_folder.absolute()}")

    def organize_single_file(self, file_path, by_type=True, by_date=True):
        """한 개의 파일을 정리"""
        try:
            source_file = Path(file_path)
            if not source_file.is_file():
                return False

            # 대상 폴더 경로 생성
            target_path = self.target_folder

            if by_type:
                file_type = self.get_file_type(source_file.name)
                target_path = target_path / file_type

            if by_date:
                year_month = self.get_year_month(source_file.name)
                target_path = target_path / year_month

            target_path.mkdir(parents=True, exist_ok=True)

            # 파일 복사
            dest_file = target_path / source_file.name
            shutil.copy2(source_file, dest_file)

            print(f"[AUTO] Organized: {source_file.name}")
            print(f"  -> {dest_file.relative_to(self.target_folder)}")
            return True

        except Exception as e:
            print(f"Error organizing {file_path}: {e}")
            return False

    def rename_files(self, pattern="{date}_{filename}"):
        """
        파일명 일괄 변경

        Args:
            pattern: 새로운 파일명 패턴
        """
        files = list(self.source_folder.glob('*.*'))

        for idx, file in enumerate(files, 1):
            old_name = file.name
            new_name = pattern.format(
                date=datetime.now().strftime('%Y%m%d'),
                filename=file.stem,
                ext=file.suffix,
                idx=str(idx).zfill(3)
            )
            new_name = f"{new_name}{file.suffix}"

            new_path = file.parent / new_name
            file.rename(new_path)

            print(f"Renamed: {old_name} -> {new_name}")


class FileWatcher(FileSystemEventHandler):
    """폴더 변화를 감지하고 자동으로 파일을 정리"""

    def __init__(self, organizer):
        self.organizer = organizer
        self.last_modified = {}

    def on_created(self, event):
        """새 파일이 추가되었을 때"""
        if event.is_directory:
            return

        # 파일 쓰기 완료 대기 (0.5초)
        time.sleep(0.5)

        print(f"[NEW FILE DETECTED] {event.src_path}")
        self.organizer.organize_single_file(event.src_path)


def watch_folder(organizer):
    """
    폴더를 계속 감시하면서 새 파일이 추가되면 자동으로 정리
    Ctrl+C 로 중지
    """
    event_handler = FileWatcher(organizer)
    observer = Observer()
    observer.schedule(event_handler, str(organizer.source_folder), recursive=False)
    observer.start()

    print(f"\n[WATCHING] Folder: {organizer.source_folder}")
    print("Press Ctrl+C to stop...\n")

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n[STOPPED] Watcher stopped")
        observer.stop()
    observer.join()


if __name__ == "__main__":
    # 사용 예제
    source = Path(__file__).parent / 'sample_files'
    target = Path(__file__).parent / 'organized_files'
    organizer = FileOrganizer(str(source), str(target))

    # 초기 셋업
    print("=== Creating Sample Files ===")
    organizer.create_sample_files()

    print("\n=== Initial Organization ===")
    organizer.organize(by_type=True, by_date=True, cleanup_source=False)

    # 폴더 감시 시작 (Ctrl+C로 중지)
    watch_folder(organizer)
