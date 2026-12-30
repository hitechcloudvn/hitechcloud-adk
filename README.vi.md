<p align="center"><img src="docs/presentation/images/banner-vi.png" alt="Agent HiTechCloud cho Google ADK: Agent ADK mẫu đọc tài khoản HiTechCloud và hỏi trước khi thao tác"></p>

# Agent HiTechCloud cho Google ADK

[English](README.md) · **Tiếng Việt**

Agent mẫu viết bằng [Agent Development Kit](https://adk.dev), dùng MCP khách hàng của [HiTechCloud](https://hitechcloud.vn) `https://mcp.hitechcloud.vn/mcp` làm `McpToolset` qua Streamable HTTP. Chạy thử bằng `adk web`, triển khai lên Vertex AI Agent Engine hoặc đăng ký vào Gemini Enterprise. Bạn cũng có thể import riêng bộ công cụ vào agent đang có.

**Showcase**: [tính năng, luồng xử lý, thành phần](docs/presentation/SHOWCASE.vi.md) · **Bài giới thiệu**: [PowerPoint](docs/presentation/hitechcloud-adk-vi.pptx), [PDF](docs/presentation/hitechcloud-adk-vi.pdf)

<p align="center"><img src="docs/presentation/images/features-vi.png" alt="Agent được thiết kế thế nào: Mặc định chỉ đọc; Có người duyệt; Token theo phiên; Chọn model; Dùng lại được; Cấu hình Agent Engine"></p>

## Cách hoạt động

<p align="center"><img src="docs/presentation/images/flow-vi.png" alt="Bạn hỏi → Agent chọn công cụ → Bạn xác nhận → Máy chủ MCP thực hiện"></p>

## Nguyên tắc của agent mẫu

1. **Mặc định chỉ đọc**: mô hình chỉ thấy công cụ được máy chủ đánh dấu `readOnlyHint: true`.
2. **Người duyệt**: khi bật ghi, mọi lệnh gọi mang `confirm: true` (tốn tiền, phá huỷ, trả bí mật) đều dừng
   chờ xác nhận của ADK, ngoài lớp kiểm tra của chính máy chủ.
3. **Không có token trong mã**: `header_provider` gắn `Authorization: Bearer ...` cho từng phiên từ
   `HITECHCLOUD_TOKEN` (hoặc token người dùng Gemini Enterprise, xem bên dưới).
4. **Chọn mô hình**: mặc định Gemini; hoặc mô hình bất kỳ của AI Gateway HiTechCloud
   (`https://ai-hub.hitechcloud.vn/gateway/v1`, tương thích OpenAI) qua LiteLLM.

## Bắt đầu nhanh

```bash
git clone https://github.com/hitechcloudvn/hitechcloud-adk && cd hitechcloud-adk
python -m venv .venv && . .venv/bin/activate
pip install -r hitechcloud_agent/requirements.txt
cp hitechcloud_agent/.env.example hitechcloud_agent/.env   # điền giá trị, không commit tệp này
adk web            # hoặc: adk run hitechcloud_agent
```

`HITECHCLOUD_TOKEN` là token cá nhân (`hbuat_...`) tạo ở my.hitechcloud.vn → **API & MCP** hoặc trong AI
Hub (https://ai-hub.hitechcloud.vn → MCP HiTechCloud của tôi). Chỉ cấp phạm vi agent cần, ví dụ
`services:read billing:read domains:read dns:read tickets:read`.

Kiểm tra kết nối không cần mô hình:

```bash
python scripts/probe_mcp.py            # không token: phải thấy 401 + metadata OAuth
HITECHCLOUD_TOKEN=hbuat_... python scripts/probe_mcp.py           # liệt kê công cụ chỉ đọc
HITECHCLOUD_TOKEN=hbuat_... python scripts/probe_mcp.py --writes  # mọi công cụ phạm vi cho phép
```

## Cấu hình

| Biến | Mặc định | Ý nghĩa |
|---|---|---|
| `HITECHCLOUD_TOKEN` | (không) | Token cá nhân gửi dạng `Authorization: Bearer` |
| `HITECHCLOUD_ALLOW_WRITES` | `0` | `1` để mở công cụ ghi; lệnh có `confirm: true` cần duyệt |
| `HITECHCLOUD_AGENT_MODEL` | `gemini-3.5-flash` | Mã mô hình Gemini, hoặc `hitechcloud/<mã mô hình>` cho AI Gateway |
| `HITECHCLOUD_AI_API_KEY` | (không) | Khoá AI Gateway `sk-...`, bắt buộc với mô hình `hitechcloud/...` |
| `HITECHCLOUD_AUTH_ID` | (không) | Mã authorization Gemini Enterprise; token người dùng đọc từ `temp:<id>` |
| `HITECHCLOUD_MCP_URL` | `https://mcp.hitechcloud.vn/mcp` | Đổi khi thử nghiệm |

Gemini cấu hình theo cách thường của ADK (`GOOGLE_API_KEY`, hoặc `GOOGLE_GENAI_USE_VERTEXAI=TRUE` kèm
`GOOGLE_CLOUD_PROJECT` / `GOOGLE_CLOUD_LOCATION`).

### Dùng mô hình AI của HiTechCloud

```bash
pip install litellm
export HITECHCLOUD_AGENT_MODEL=hitechcloud/<mã mô hình lấy từ GET /models>
export HITECHCLOUD_AI_API_KEY=sk-...
adk web
```

Xem danh sách mô hình:
`curl -s https://ai-hub.hitechcloud.vn/gateway/v1/models -H "Authorization: Bearer $HITECHCLOUD_AI_API_KEY"`.
Chi phí trừ vào ví AI Hub.

## Dùng lại toolset trong agent của bạn

```python
from google.adk.agents import LlmAgent
from hitechcloud_agent.tooling import hitechcloud_toolset

agent = LlmAgent(
    name="ops_helper",
    model="gemini-3.5-flash",
    instruction="... đưa vào quy tắc xác nhận và dữ liệu không tin cậy từ hitechcloud_agent/agent.py ...",
    tools=[hitechcloud_toolset(allow_writes=False)],
)
```

## Triển khai lên Vertex AI Agent Engine (Agent Runtime)

1. Cất token vào Secret Manager và cho service account của agent quyền đọc
   (`roles/secretmanager.secretAccessor`):

   ```bash
   printf %s "hbuat_..." | gcloud secrets create hitechcloud-token --data-file=-
   ```

2. Chép `hitechcloud_agent/agent_engine_config.example.json` thành
   `hitechcloud_agent/.agent_engine_config.json` (đã git-ignore). Tệp ánh xạ `HITECHCLOUD_TOKEN` sang secret
   và giữ agent ở chế độ chỉ đọc. Khi triển khai, đừng để token trong `.env`.

3. Triển khai:

   ```bash
   adk deploy agent_engine --project=YOUR_PROJECT --region=us-central1 \
     --display_name="HiTechCloud assistant" hitechcloud_agent
   ```

   Ghi lại tên tài nguyên `projects/.../locations/.../reasoningEngines/RESOURCE_ID`.

## Đăng ký vào Gemini Enterprise

Trên Google Cloud console: **Gemini Enterprise → ứng dụng của bạn → Agents → Add agent → Custom agent via
Agent Runtime**, bỏ qua **Authorizations**, nhập tên, mô tả và đường dẫn tài nguyên Agent Runtime ở bước
triển khai. Service account Discovery Engine cần **Vertex AI User** và **Vertex AI Viewer**. Tương đương
REST: `POST .../collections/default_collection/engines/APP_ID/assistants/default_assistant/agents` với
`adkAgentDefinition.provisionedReasoningEngine.reasoningEngine` là đường dẫn trên.

### Một tài khoản cho mỗi agent (được hỗ trợ)

Với secret ở trên, mọi người dùng agent đều thao tác trên **một** tài khoản HiTechCloud sở hữu token (ví dụ
agent vận hành nội bộ của một công ty). Giữ token chỉ đọc trừ khi thật sự cần ghi.

### OAuth theo từng người dùng (chưa hỗ trợ)

Gemini Enterprise có thể chuyển token riêng của từng người dùng vào session state (`temp:<AUTH_ID>`, agent
này đọc khi đặt `HITECHCLOUD_AUTH_ID`), nhưng tài nguyên authorization (`serverSideOauth2`) cần client bí
mật có client secret, trong khi máy chủ uỷ quyền HiTechCloud chỉ cấp client công khai và bắt buộc PKCE
(S256). Khi chưa xác nhận chạy được, hãy dùng một tài khoản cho mỗi agent. Metadata:
`https://mcp.hitechcloud.vn/.well-known/oauth-authorization-server`.

## Phát triển

[![CI](https://github.com/hitechcloudvn/hitechcloud-adk/actions/workflows/ci.yml/badge.svg)](https://github.com/hitechcloudvn/hitechcloud-adk/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

```bash
pip install -r hitechcloud_agent/requirements.txt pytest ruff
ruff check . && ruff format --check .
python -m pytest -q        # không cần mạng, khoá Gemini hay token HiTechCloud
```

## Liên kết

1. Hướng dẫn MCP: https://developers.hitechcloud.vn/ket-noi-mcp
2. Tài liệu MCP khách hàng: https://developers.hitechcloud.vn/mcp-khach-hang
3. AI Hub và AI Gateway: https://developers.hitechcloud.vn/ai-hub
4. Công cụ MCP trong ADK: https://adk.dev/tools-custom/mcp-tools/
5. Hỗ trợ: https://support.hitechcloud.vn

## Giấy phép

[MIT](LICENSE)

## Tài liệu dự án

[Giấy phép](LICENSE) · [Chính sách bảo mật](SECURITY.md) · [Đóng góp](CONTRIBUTING.md) · [Quy tắc ứng xử](CODE_OF_CONDUCT.md) · [Hỗ trợ](SUPPORT.md) · [Nhật ký thay đổi](CHANGELOG.md)
