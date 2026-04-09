# 파일 자동화 도구 (File Automation)

파일을 **자동으로 정리, 분류, 감시**하는 Python 도구입니다.

## 주요 기능

### 1. 파일 분류 정리
- **파일 타입별 분류**: PDF, 문서, 스프레드시트 등으로 자동 분류
- **날짜별 분류**: 파일명에서 연월(YYYY-MM) 자동 추출
- **유연한 날짜 감지**: `2025_08`, `2026-03`, `2024 12` 등 다양한 포맷 지원

### 2. 폴더 실시간 감시
- 폴더 변화 자동 감지
- 새 파일 추가 시 즉시 자동 정리
- Ctrl+C로 쉽게 중지

### 3. 파일명 정규화
- 파일명 일괄 변경
- 특수문자 처리 (커스텀 패턴 지원)

## 설치

### 필수 라이브러리
```bash
pip install watchdog
```

## 사용 방법

### 기본 실행 (자동 감시 포함)
```bash
python organize_files.py
```

- 샘플 파일 자동 생성
- 초기 정리 수행
- 폴더 감시 시작 (실시간으로 새 파일 정리)
- Ctrl+C로 중지

### 코드에서 직접 사용

```python
from organize_files import FileOrganizer

# 초기화
source = 'sample_files'
target = 'organized_files'
organizer = FileOrganizer(source, target)

# 폴더의 모든 파일 정리
organizer.organize(by_type=True, by_date=True)

# 한 개의 파일만 정리
organizer.organize_single_file('sample_files/document.pdf')

# 파일명 일괄 변경
organizer.rename_files(pattern="{date}_{filename}")
```

## 폴더 구조

정리 후 결과:
```
organize_files.py
├── sample_files/                    ← 원본 파일
│   └── 도경원_2025_08_24.docx
│
└── organized_files/                 ← 정리된 파일
    ├── PDF Files/
    │   ├── 2025-08/
    │   │   └── file.pdf
    │   └── 2026-03/
    │       └── file.pdf
    ├── Documents/
    │   ├── 2025-08/
    │   │   └── document.docx
    │   └── Unknown/                 ← 날짜 없는 파일
    │       └── no_date.docx
    └── Spreadsheets/
        └── 2026-03/
            └── data.xlsx
```

## 지원 파일 타입

| 확장자 | 분류 |
|--------|------|
| pdf | PDF Files |
| docx, doc | Documents |
| xlsx, xls | Spreadsheets |
| 기타 | Others |

## 날짜 포맷 예시

다음 포맷들이 모두 감지됩니다:
- `document_2025_08.pdf` → `2025-08`
- `report-2026-03-15.xlsx` → `2026-03`
- `invoice 2024 12 data.pdf` → `2024-12`
- `no_date_file.pdf` → `Unknown`

## 주요 메서드

### FileOrganizer

```python
organize(by_type=True, by_date=True, cleanup_source=False)
# 폴더의 모든 파일 정리

organize_single_file(file_path)
# 한 개의 파일 정리

rename_files(pattern="{date}_{filename}")
# 파일명 일괄 변경

create_sample_files()
# 테스트용 샘플 파일 생성
```

### FileWatcher

```python
watch_folder(organizer)
# 폴더 감시 시작 (Ctrl+C로 중지)
```

## 옵션

```python
# organize() 메서드의 옵션
organize(
    by_type=True,        # 파일 타입별로 분류할지 여부
    by_date=True,        # 날짜별로 분류할지 여부
    cleanup_source=False  # 원본 파일 삭제할지 여부
)
```

## 참고사항

- 파일은 **복사**되며, 원본은 삭제되지 않습니다 (`cleanup_source=False` 기본값)
- 동일한 이름의 파일이 존재하면 덮어씁니다
- 감시 모드에서는 파일 쓰기 완료를 위해 0.5초 대기합니다

## 라이선스

MIT License

