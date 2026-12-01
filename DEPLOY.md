# 在线部署

目标：把 `src/concept_life/app.py` 部署到 Streamlit Community Cloud，让讨论区的同学直接打开网址。

## 已准备好的东西

- GitHub 仓库已公开：https://github.com/ssanakkana/concept_life
- `requirements.txt` 已补上 `networkx>=3.4.2`，并把 Streamlit 固定到 `>=1.67`。
- 运行所需的预计算产物已提交到 `data/processed/` 和 `runs/`：
  - `data/processed/` 约 5.8 MB（不含可选的 37 MB `papers.jsonl`）。
  - `runs/` 只提交 demo 需要的 summary / metrics JSON。
- `data/processed/papers.jsonl` 没有提交；它是可选的“关联论文标题”证据，缺失时 demo 会跳过对应展开项，不影响首页、地图、时间线、工作台和预测。

## 部署步骤

1. 打开一键部署页：

   https://share.streamlit.io/deploy?repository=ssanakkana/concept_life&branch=main&mainModule=src/concept_life/app.py

2. 用 GitHub 账号登录并授权 Streamlit。
3. 确认三个字段：
   - Repository：`ssanakkana/concept_life`
   - Branch：`main`
   - Main file path：`src/concept_life/app.py`
4. App URL 取一个短名字，例如 `concept-life`，点 **Deploy**。
5. 第一次构建会安装 `requirements.txt`，通常需要几分钟。构建完成后会得到：

   ```text
   https://concept-life.streamlit.app
   ```

6. 打开这个网址，确认首页 12 拍、研究版图、概念工作台、预测与验证都能打开。
7. 把网址替换到 `docs/ONLINE_DISCUSSION.md` 的 `{{DEMO_URL}}`。

## 本地验证

```bash
uv sync
uv run streamlit run src/concept_life/app.py
uv run python scripts/smoke_demo.py
uv run python -m unittest discover -s tests
```

## 说明

- Streamlit Community Cloud 需要你自己的 GitHub 登录授权，AI 不能代替你完成这一步。
- 如果修改了 `data/processed/` 或 `runs/` 里的产物，需要 `git add -f`，因为 `.gitignore` 默认忽略这两个目录。
- 不要提交 `poster/demo.mp4`（328 MB）；视频上传到 B 站、OneDrive 或其他外部视频平台，再把链接填到讨论区。
- 海报已转成图片：`poster/Concept_Life_Poster_V5.png`（4.4 MB）和 `poster/Concept_Life_Poster_V5_web.jpg`（1.6 MB），讨论区用后者即可。


## 如果出现“访问被阻止，请联系支持”

这是 Streamlit Community Cloud 的 **403 反滥用拦截**，不是仓库、依赖或数据的问题。常见原因是自动监控把新账号/频繁部署误判成滥用，表现为登录或部署时出现：

```text
Your account has exceeded the fair-use limits and was blocked by the system.
Code: 403
```

处理方式：

1. 打开 Streamlit 的官方说明：
   https://docs.streamlit.io/knowledge-base/deploy/login-attempt-to-streamlit-community-cloud-fails-with-error-403
2. 按官方路径提交 Snowflake 支持 case：
   https://docs.streamlit.io/knowledge-base/deploy/how-to-submit-a-support-case-for-streamlit-community-cloud
3. 在 case 里写清：
   - GitHub 用户名：`ssanakkana`
   - 错误：403 / fair-use block
   - 用途：AI3602 课程项目，第一次部署
   - 仓库：https://github.com/ssanakkana/concept_life
   - 请求：请人工复核并解除误判

这是账号级拦截，清 cookie、换浏览器通常没用；需要支持人员解锁。

如果 Streamlit Cloud 一直不可用，备选是 Hugging Face Spaces（Streamlit SDK）或 Render；需要对应的账号授权。讨论区在部署完成前可以先放 `experiments/homepage_native_final.png` 截图和本地运行命令。
