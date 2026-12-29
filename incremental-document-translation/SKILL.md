---
name: incremental-document-translation
description: Translate missing text in user-provided documents while preserving the source and existing translations.
---

# 普通文件增量翻译
用户投入文件时，默认检查全文，将缺少中文译文的外文译成中文；用户另有指定时，按指定语言和范围处理。
保留原文和已有译文，只补缺，不重复翻译或覆盖已有内容。将译文放在原文附近，尽量保持文件结构和格式。
可用时优先参考项目术语和已有译法，结合上下文保持一致；看不到的资料不要声称已查阅。
不改动公式、数据、图片等无关内容。另存译文副本，检查漏译、重复及术语后交付文件。
遇到无法读取、识别或安全编辑的部分，以及无法保留的格式，简要说明；对应关系不确定时不要贸然覆盖。只有必要时才询问用户。

## 中英工程术语核对
中英工程翻译时，先尝试通过已授权的 GitHub 访问方式读取私有仓库 Mdalssm/SDM-Global-Engineering-Knowledge 的 main/09_Terminology/工程术语_通用参考清单.md：

https://github.com/Mdalssm/SDM-Global-Engineering-Knowledge/blob/main/09_Terminology/工程术语_通用参考清单.md

翻译前查找相关术语，交付前对本次补译部分再次核对。结合上下文优先采用清单中的对应译名；用户或项目明确指定优先，同词多译按语境判断，未命中则正常翻译。保留已有译文，不为术语一致性改动已有内容。

若无法访问或读取清单，明确说明术语核对未完成，并请用户提供可访问的清单；不得声称已读取或核对。其他语言不套用此中英清单。
