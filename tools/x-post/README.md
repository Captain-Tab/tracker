# X 帖子读取工具

需要 Node.js 22、curl 和 X 应用级 Bearer Token。工具可由终端或任意 Skill 调用。Token 从项目根目录的 `.env` 或进程环境读取，进程环境优先。

```dotenv
X_BEARER_TOKEN=你的应用级令牌
# 直连不通时配置已运行的代理，例如本机 ClashX
X_API_PROXY=http://127.0.0.1:7890
# 默认 1 美元，设为 0 时仅在余额已为零时提醒
X_LOW_BALANCE_USD=1
```

```bash
node tools/x-post/read.mjs --balance
node tools/x-post/read.mjs 'https://x.com/0xSnow338/status/2129943259606847705'
node tools/x-post/read.mjs 2126580482926391398
```

工具在读取前查询可用余额，低于阈值时向标准错误发出提醒。余额查询失败时会提示原因并继续读取帖子。正文按 Article 的 `plain_text`、长帖的 `note_tweet.text`、普通帖的 `text` 依次选择。JSON 保留原始字段和附件元数据，图片与视频内容需另行读取。

X 当前公开列价为每条帖子资源 0.005 美元，其他计费资源可能另计。实扣、余额接口适用条件与最新价格以官方为准。[计费文档](https://docs.x.com/x-api/getting-started/pricing) · [余额接口](https://docs.x.com/x-api/usage/get-usage-credits)
