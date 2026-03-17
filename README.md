# cinepulse

第二阶段增强已实现：

- GitHub 能力：`#github owner/repo`、`#repo owner/repo`、`#read owner/repo path/to/file`
- 权限控制：支持 `OWNER_USER_IDS`、`ADMIN_USER_IDS`，且仅管理员可调用 `#github` 与 `#read`
- 命令路由器：命令处理与普通聊天拆分
- 错误提示：仓库不存在、文件不存在、token 未配置、GitHub rate limit

## 环境变量

- `OPENAI_API_KEY`：OpenAI Key
- `OPENAI_BASE_URL`：默认 `https://api.openai.com/v1`
- `OPENAI_MODEL`：默认 `gpt-4.1-mini`
- `GITHUB_TOKEN`：GitHub API Token
- `OWNER_USER_IDS`：逗号分隔用户 ID
- `ADMIN_USER_IDS`：逗号分隔用户 ID

## 运行

```bash
python3 main.py
```

输入格式：`<user_id> <message>`

示例：

```text
10001 #repo openai/openai-python
10001 #github openai/openai-python
10001 #read openai/openai-python README.md
10002 你好
```
