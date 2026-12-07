# ACL4SSR 规则冲突

最近一次例行校验月份为 2026-12。

表格列出自定义规则和上游规则对同一域名给出不同分流结果的情况。
订阅将自定义规则集放在所有上游规则集前面。

| 域名 | 自定义决策 | 上游规则集 | 上游命中 | 上游决策 |
| --- | --- | --- | --- | --- |
| `act.qq.com` | DIRECT | [BanProgramAD.list](https://github.com/ACL4SSR/ACL4SSR/blob/master/Clash/BanProgramAD.list) | `DOMAIN-SUFFIX,act.qq.com` | REJECT |
| `ad.qun.qq.com` | DIRECT | [BanProgramAD.list](https://github.com/ACL4SSR/ACL4SSR/blob/master/Clash/BanProgramAD.list) | `DOMAIN-SUFFIX,ad.qun.qq.com` | REJECT |
| `bugly.qq.com` | DIRECT | [BanProgramAD.list](https://github.com/ACL4SSR/ACL4SSR/blob/master/Clash/BanProgramAD.list) | `DOMAIN-SUFFIX,bugly.qq.com` | REJECT |
| `pingma.qq.com` | DIRECT | [BanProgramAD.list](https://github.com/ACL4SSR/ACL4SSR/blob/master/Clash/BanProgramAD.list) | `DOMAIN-SUFFIX,pingma.qq.com` | REJECT |
| `report.qq.com` | DIRECT | [BanProgramAD.list](https://github.com/ACL4SSR/ACL4SSR/blob/master/Clash/BanProgramAD.list) | `DOMAIN-SUFFIX,report.qq.com` | REJECT |
| `steamcontent.com` | PROXY | [ChinaDomain.list](https://github.com/ACL4SSR/ACL4SSR/blob/master/Clash/ChinaDomain.list) | `DOMAIN-SUFFIX,steamcontent.com` | DIRECT |
| `steamcontent.com` | PROXY | [SteamCN.list](https://github.com/ACL4SSR/ACL4SSR/blob/master/Clash/Ruleset/SteamCN.list) | `DOMAIN-SUFFIX,steamcontent.com` | DIRECT |
| `wxsnsdy.wxs.qq.com` | DIRECT | [BanProgramAD.list](https://github.com/ACL4SSR/ACL4SSR/blob/master/Clash/BanProgramAD.list) | `DOMAIN,wxsnsdy.wxs.qq.com` | REJECT |
| `wxsnsdythumb.wxs.qq.com` | DIRECT | [BanProgramAD.list](https://github.com/ACL4SSR/ACL4SSR/blob/master/Clash/BanProgramAD.list) | `DOMAIN,wxsnsdythumb.wxs.qq.com` | REJECT |
