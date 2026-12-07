# Privacy and Responsible Deployment
- Demo records are synthetic and stored in local SQLite.
- Do not add face recognition, identity tracking or unnecessary personal identifiers.
- The camera page does not activate a webcam and displays a no-images-stored notice.
- Any future edge vision module should process frames in memory, discard frames immediately, and persist only aggregate counts.
- Retention cleanup deletes old operational event rows; take a backup before applying it.
- Production requires access controls, encryption, audit review, signage/consent or other lawful basis, documented retention, and security testing.
