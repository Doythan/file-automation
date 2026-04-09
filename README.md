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

### 환경 요구사항
- Python 3.7 이상

### 필수 라이브러리

**외부 패키지:**
```bash
pip install watchdog
```

**표준 라이브러리 (별도 설치 불필요):**
- `os` - 파일시스템 작업
- `shutil` - 파일 복사/이동
- `time` - 시간 지연
- `re` - 정규식 (날짜 추출)
- `pathlib` - 경로 관리
- `datetime` - 날짜/시간 처리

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
from organize_files import FileOrganizer, watch_folder
from pathlib import Path

# 1. 초기화
source = 'sample_files'
target = 'organized_files'
organizer = FileOrganizer(source, target)

# 2. 샘플 파일 생성 (테스트용)
organizer.create_sample_files()

# 3. 모든 파일 정리 (타입별 + 날짜별)
organizer.organize(by_type=True, by_date=True, cleanup_source=False)

# 4. 다양한 분류 옵션
organizer.organize(by_type=True, by_date=False)  # 타입별만
organizer.organize(by_type=False, by_date=True)  # 날짜별만
organizer.organize(by_type=False, by_date=False)  # 분류 없음

# 5. 한 개 파일만 정리
organizer.organize_single_file('sample_files/document.pdf')

# 6. 파일명 일괄 변경
organizer.rename_files(pattern="{date}_{filename}")
# 결과: 20260409_document.docx

organizer.rename_files(pattern="{idx}_{filename}{ext}")
# 결과: 001_file1.pdf, 002_file2.docx, ...

# 7. 폴더 감시 시작 (Ctrl+C로 중지)
watch_folder(organizer)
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
| `.pdf` | PDF Files |
| `.docx`, `.doc` | Documents |
| `.xlsx`, `.xls` | Spreadsheets |
| 기타 확장자 | Others |

**참고:** 지원하지 않는 확장자는 `Others` 폴더에 분류됩니다.

## 날짜 포맷 감지 규칙

다음 포맷들이 모두 감지됩니다:

### 패턴 1: YYYY[-_\s]MM (구분자 포함)
- `document_2025_08.pdf` → `2025-08`
- `report-2026-03-15.xlsx` → `2026-03`
- `invoice 2024 12 data.pdf` → `2024-12`
- `도경원_2025_08_24.docx` → `2025-08`

### 패턴 2: YYYYMMDD (8자리 연속)
- `20240515_invoice.pdf` → `2024-05` ✅
- `202403report.xlsx` → `2024-03` ✅
- `file_20251231.docx` → `2025-12` ✅

### 감지 불가
- `no_date_file.pdf` → `Unknown`
- `20241599_invoice.pdf` → `Unknown` (유효하지 않은 월: 15)
- `20240515` (파일명 전체가 날짜) → 감지 가능

**감지 규칙:**

**패턴 1:** `YYYY[-_\s]MM` (정규식)
- `YYYY`: 4자리 연도
- `[-_\s]`: 하이픈, 언더스코어, 공백 중 하나
- `MM`: 1~2자리 월

**패턴 2:** `YYYYMMDD` (정규식)
- `YYYY`: 4자리 연도
- `MM`: 정확히 2자리 월 (01-12)
- `DD`: 정확히 2자리 일 (무시되고 년-월만 추출)
- 뒤에 파일명이 계속되어도 상관없음

## 주요 메서드

### FileOrganizer 클래스

#### `organize(by_type=True, by_date=True, cleanup_source=False)`
폴더의 **모든 파일**을 정리합니다.
- `by_type` (bool): 파일 타입별 분류 여부 (기본값: True)
- `by_date` (bool): 날짜별 분류 여부 (기본값: True)
- `cleanup_source` (bool): 원본 파일 삭제 여부 (기본값: False)

```python
organizer.organize(by_type=True, by_date=True, cleanup_source=False)
```

#### `organize_single_file(file_path, by_type=True, by_date=True)`
**한 개의 파일**만 정리합니다. (주로 감시 모드에서 자동으로 호출)
- `file_path` (str): 정리할 파일 경로
- 반환값: bool (성공 여부)

```python
organizer.organize_single_file('path/to/file.pdf')
```

#### `rename_files(pattern="{date}_{filename}")`
source 폴더의 모든 파일명을 일괄 변경합니다.
- `pattern` (str): 새 파일명 패턴

**패턴 변수:**
- `{date}` - 현재 날짜 (YYYYMMDD 형식)
- `{filename}` - 원래 파일명 (확장자 제외)
- `{ext}` - 파일 확장자
- `{idx}` - 순서 (001, 002, 003...)

```python
# 예시
organizer.rename_files(pattern="{date}_{filename}")
# 결과: 20260409_document.docx

organizer.rename_files(pattern="{idx}_{filename}{ext}")
# 결과: 001_document.docx, 002_report.pdf
```

#### `create_sample_files()`
테스트용 샘플 파일 자동 생성합니다.

```python
organizer.create_sample_files()
```

#### 내부 메서드

```python
get_file_type(filename)
# 파일 확장자로 타입 결정 (PDF Files, Documents, Spreadsheets, Others)

get_year_month(filename)
# 파일명에서 날짜(YYYY-MM) 추출. 형식을 찾을 수 없으면 'Unknown' 반환
```

### FileWatcher 클래스 & watch_folder() 함수

#### `watch_folder(organizer)`
폴더를 계속 감시하면서 새 파일이 추가되면 자동으로 정리합니다.
- Ctrl+C를 눌러 감시 중지
- 내부적으로 `watchdog` 라이브러리 사용

```python
watch_folder(organizer)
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

### 파일 처리
- 파일은 **복사**되며, 원본은 삭제되지 않습니다 (`cleanup_source=False` 기본값)
- `cleanup_source=True`로 설정하면 원본 파일이 삭제됩니다
- 동일한 이름의 파일이 이미 존재하면 **덮어씁니다**

### 분류 옵션
- `by_type=False`인 경우 파일 타입별 폴더 생성 안함
- `by_date=False`인 경우 날짜별 폴더 생성 안함
- 둘 다 `False`인 경우 모든 파일이 `target_folder` 루트에 복사됨

### 감시 모드
- 폴더 감시 시 새 파일이 완전히 쓰여질 때까지 기다리기 위해 **0.5초 대기**
- 매우 큰 파일의 경우 더 많은 대기 시간이 필요할 수 있음
- 하위 폴더는 감시하지 않습니다 (`recursive=False`)

### 날짜 감지
- 파일명에서 첫 번째로 발견된 `YYYY[-_\s]MM` 패턴 사용
- 날짜를 찾을 수 없으면 `Unknown` 폴더에 분류

### 성능
- 많은 파일을 처리할 때는 `organize()` 메서드 사용
- 감시 모드는 지속적으로 실행되므로 리소스 모니터링 권장

## 라이선스

MIT License

