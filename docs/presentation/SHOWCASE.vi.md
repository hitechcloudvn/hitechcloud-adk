<p align="center"><img src="images/banner-vi.png" alt="Agent HiTechCloud cho Google ADK"></p>

# Showcase: Agent HiTechCloud cho Google ADK

[English](SHOWCASE.md) · **Tiếng Việt** · [Về README](../../README.vi.md)

Agent ADK mẫu đọc tài khoản HiTechCloud và hỏi trước khi thao tác.

Tải về: [PowerPoint](hitechcloud-adk-vi.pptx) · [PDF](hitechcloud-adk-vi.pdf)

## Agent mẫu giải quyết sẵn việc gì

| Trước đây | Với dự án này |
| --- | --- |
| Model nhìn thấy cả công cụ đặt mua hay xoá | Mặc định model chỉ thấy công cụ có readOnlyHint |
| Token bị viết thẳng vào mã của agent | Header provider gắn token cho từng phiên |
| Agent gắn chặt với một hãng model | Mặc định Gemini, hoặc model của AI Gateway qua LiteLLM |

## Agent được thiết kế thế nào

<img src="images/features-vi.png" alt="Mặc định chỉ đọc; Có người duyệt; Token theo phiên; Chọn model; Dùng lại được; Cấu hình Agent Engine">

## Yêu cầu đi tới tài khoản thế nào

<img src="images/flow-vi.png" alt="Bạn hỏi → Agent chọn công cụ → Bạn xác nhận → Máy chủ MCP thực hiện">

## Trong repo có gì

| Thành phần | Nhiệm vụ |
| --- | --- |
| hitechcloud_agent/agent.py | Agent gốc và phần chỉ dẫn |
| hitechcloud_agent/tooling.py | Bộ công cụ, bộ lọc, cách lấy token và quy tắc xác nhận |
| agent_engine_config.example.json | Thiết lập mẫu cho Agent Engine |
| scripts/probe_mcp.py | Kết nối máy chủ MCP và liệt kê những gì máy chủ có |

## Chạy lần đầu trên máy của bạn

1. Tạo token cá nhân chỉ có quyền đọc
2. Cài thư viện và chọn model
3. Chạy adk web và hỏi dịch vụ nào hết hạn trong tháng
4. Triển khai lên Agent Engine khi kết quả đã ổn

```bash
git clone https://github.com/hitechcloudvn/hitechcloud-adk
cd hitechcloud-adk
pip install -r hitechcloud_agent/requirements.txt
cp hitechcloud_agent/.env.example hitechcloud_agent/.env

# check the connection without a model
HITECHCLOUD_TOKEN=hbuat_... python scripts/probe_mcp.py

adk web
```

## Điều cần biết

- **Một token là một tài khoản.** Dùng HITECHCLOUD_TOKEN thì mọi người dùng agent cùng thao tác một tài khoản
- **Đăng nhập từng người.** Máy chủ chưa hỗ trợ OAuth từng người dùng trong Gemini Enterprise
- **Đây là bản mẫu.** Rà lại chỉ dẫn và phạm vi quyền trước khi giao cho cả nhóm

## Xem trước bài giới thiệu

[<img src="images/deck-vi.png" alt="Xem trước bài giới thiệu">](hitechcloud-adk-vi.pdf)
