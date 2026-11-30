# mind-upload.com の参加台帳

全8案件の合成ケースに対する検算結果を記録します。[参加ガイド](https://mind-upload.com/ja/contribute/)から案件を選べます。

- `status.json` に、更新時点の案件別受付件数を収録しています。
- `cases/<案件>.json` に、独立検算で一致した値、版、ケース番号、SHA-256 と受付番号を収録しています。
- `published/<案件>.json` で、編集者が採用し公開を選んだ提案を読めます。
- `notes/<提案ID>.json` は編集の受付記録で、投稿時の本文は端末で暗号化されています。

公式リポジトリの GitHub Actions がこのブランチを更新します。[クライアントと検算コード](https://github.com/yasufumi-nakata/mind-upload/tree/main/participation)
