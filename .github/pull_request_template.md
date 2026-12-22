<!-- 日本語・英語のどちらで書いても構いません。手順は CONTRIBUTING.md にあります。 -->
<!-- Write in Japanese or English. See CONTRIBUTING.md for the steps. -->

## 変更の概要 / Summary

## 関連するIssue / Related issues

<!-- 例 / Example: Closes #123 -->

## 根拠 / Evidence

<!-- 主張を変えた場合は、資料（DOIまたはURL）、参照箇所（頁・図・表）、確認した範囲（全文・要旨・図説明）を記載してください。 -->
<!-- For changed claims, give the source (DOI or URL), the location (page, figure or table) and what you read (full text, abstract or caption). -->

## 確認 / Checks

<!-- 該当しない項目は「該当なし」と書いてください。/ Mark items that do not apply as N/A. -->

- [ ] `python3 -m unittest discover -s tests -v`
- [ ] `node --test tests/*.test.mjs`
- [ ] `python3 scripts/build_site.py` を実行し、生成物をコミットしました / I ran the build and committed the generated files
- [ ] `python3 scripts/check_site.py`
- [ ] 英語と日本語の主張・引用・図をそろえました / English and Japanese claims, citations and figures match
- [ ] 生成されたHTMLを直接編集していません / I did not edit generated HTML by hand
- [ ] 論文本文、PDF、認証情報、個人情報、非公開の保存先を含めていません / No full texts, PDFs, credentials, personal data or private storage locations
- [ ] 表示を変えた場合は、デスクトップとスマートフォンの画面を確認し、画面写真を添付しました / For layout changes, I checked desktop and mobile views and attached screenshots
- [ ] 実験ノートの数値を変えた場合は、[実行手順](https://github.com/yasufumi-nakata/mind-upload/blob/main/analysis/README.md)に沿って該当する計算、公開集計値と日英の表示を照合しました / For revised results, I checked the affected calculation, published aggregates and both languages using the run instructions.
- [ ] `participation/` を変えた場合は、`participation/README.md` の手順に従い、`python3 scripts/build_participation.py` で配布物を再生成しました / For changes to `participation/`, I followed `participation/README.md` and regenerated the client
