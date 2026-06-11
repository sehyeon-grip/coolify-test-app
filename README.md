# coolify-test-app

Coolify 배포 테스트용 미니 웹 서비스. 외부 의존성 없이 Python 표준 라이브러리만 사용해서 빌드가 빠르고 실패할 게 없다.

## 엔드포인트

| 경로 | 설명 |
|---|---|
| `/` | 컨테이너 정보(호스트명, 시간, 요청 수)를 보여주는 HTML 페이지 |
| `/health` | 헬스체크 — `{"status": "ok"}` |
| `/api/info` | 컨테이너 정보 JSON |

## 로컬 테스트

```bash
docker build -t coolify-test-app .
docker run --rm -p 8000:8000 coolify-test-app
# http://localhost:8000 접속
```

또는:

```bash
docker compose up --build
```

## Coolify 배포

1. Coolify에서 **New Resource → Application** 선택
2. 소스는 Git 레포 푸시 후 연결하거나, 서버에 압축을 풀고 로컬 경로 기반으로 설정
3. **Build Pack: Dockerfile** 선택 (또는 Docker Compose 선택 시 `docker-compose.yml` 사용)
4. **Port: 8000** 지정
5. 환경변수(선택): `APP_NAME`, `APP_MESSAGE`, `PORT`
6. Deploy → 도메인 접속해서 페이지 뜨면 성공

헬스체크 경로는 `/health`로 설정하면 된다.
