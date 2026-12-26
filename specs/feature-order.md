# Feature order — owning feature for each task in the sequential list

**Derived 2026-12-24** from the sequential (wave-concatenated) list in
[`task-order.md`](task-order.md), which is derived from
[`task-depends-tree.md`](task-depends-tree.md) and the feature `tasks.md` files.
Not authoritative: `tasks.md` tick state wins; regenerate after ticks or
dependency changes.

## How to read it

- The sequential list is dependency order, **not** feature order: features
  recur across 169 consecutive runs over 31 waves. A feature is
  complete only when **all** of its tasks in the per-feature index below are
  ticked `[X]` — finishing its first run does not complete it.
- Run lines give task IDs in execution order. `[P]` = parallel-approved in
  `tasks.md`; `⚠00X` = gate on feature 00X (buildable against stand-ins,
  not closable until that feature's producer exists — see the gates register
  in `task-order.md`). Titles are in `task-order.md`.
- The `speckit-implement-all` skill consumes this file: it works run by run,
  switching feature as the runs dictate, and loops until every feature's
  index is fully ticked.

## Summary by first appearance

| Feature | Open tasks | Already done | Waves spanned | Runs |
|---|---|---|---|---|
| 001 · Appliance installation and isolation | 31 | 17 | 1–17 | 17 |
| 002 · Web application protection | 19 | 13 | 1–13 | 13 |
| 003 · Secure administration and documentation | 49 | 9 | 1–17 | 17 |
| 004 · Monitoring and incident response | 30 | 12 | 1–12 | 12 |
| 005 · Updates, backup and recovery | 41 | 18 | 1–20 | 20 |
| 006 · Setup wizard and configuration API | 15 | 47 | 1–10 | 10 |
| 007 · Docker distribution and installation variants | 33 | 6 | 1–29 | 29 |
| 008 · Rule updates | 44 | 12 | 1–31 | 31 |
| 009 · Consolidation | 44 | 18 | 1–20 | 20 |
| **Total** | **306** | **152** | 1–31 | 169 |

## Sequential runs

1. **Wave 1 — 001 · Appliance installation and isolation** (5): T004, T008, T012, T015, T017
2. **Wave 1 — 002 · Web application protection** (5): T004, T009, T019, T020 ⚠001, T022 ⚠001,003,004,005
3. **Wave 1 — 003 · Secure administration and documentation** (12): T004, T007 ⚠001, T009, T011 ⚠001, T012, T014, T018, T025 ⚠004, T028, T031 ⚠001,005,006,008, T034 ⚠001, T037
4. **Wave 1 — 004 · Monitoring and incident response** (9): T004, T008, T012, T017, T019, T022, T025, T027, T031
5. **Wave 1 — 005 · Updates, backup and recovery** (9): T004, T008, T012, T017, T021, T028, T035, T040, T043
6. **Wave 1 — 006 · Setup wizard and configuration API** (3): T045, T049, T051
7. **Wave 1 — 007 · Docker distribution and installation variants** (2): T001 ⚠006, T009
8. **Wave 1 — 008 · Rule updates** (10): T002 ⚠002,005,006,007, T006, T008 ⚠005, T010 ⚠005, T013 ⚠002, T015 ⚠002,005, T017 ⚠002,005, T019 ⚠005, T021 ⚠002, T024 ⚠003,005
9. **Wave 1 — 009 · Consolidation** (11): T003[P], T006, T008, T010 ⚠005, T012, T021, T025, T032 ⚠005,008, T039, T045, T050 ⚠005
10. **Wave 2 — 001 · Appliance installation and isolation** (1): T018
11. **Wave 2 — 002 · Web application protection** (1): T015
12. **Wave 2 — 003 · Secure administration and documentation** (8): T005 ⚠001,002, T008 ⚠002, T015 ⚠002, T026, T029, T032, T035, T038
13. **Wave 2 — 004 · Monitoring and incident response** (8): T005, T009, T013, T020, T023, T026, T028, T032
14. **Wave 2 — 005 · Updates, backup and recovery** (6): T009, T013 ⚠001, T018, T029, T041, T044
15. **Wave 2 — 006 · Setup wizard and configuration API** (2): T050, T052 ⚠001,002
16. **Wave 2 — 007 · Docker distribution and installation variants** (2): T002, T010
17. **Wave 2 — 008 · Rule updates** (3): T011, T022, T025
18. **Wave 2 — 009 · Consolidation** (5): T013 ⚠005, T022, T026, T040 ⚠003,004, T046 ⚠001,005,007,008
19. **Wave 3 — 001 · Appliance installation and isolation** (4): T019, T022, T025, T028
20. **Wave 3 — 002 · Web application protection** (2): T016, T017
21. **Wave 3 — 003 · Secure administration and documentation** (7): T017 ⚠005, T019, T022, T027, T030, T036, T039
22. **Wave 3 — 004 · Monitoring and incident response** (3): T006, T015 ⚠003, T029
23. **Wave 3 — 005 · Updates, backup and recovery** (4): T025, T030, T042, T045
24. **Wave 3 — 006 · Setup wizard and configuration API** (1): T053
25. **Wave 3 — 007 · Docker distribution and installation variants** (1): T011
26. **Wave 3 — 008 · Rule updates** (1): T026 ⚠005
27. **Wave 3 — 009 · Consolidation** (5): T014, T023 ⚠005, T027, T041, T047
28. **Wave 4 — 001 · Appliance installation and isolation** (4): T020, T023, T026, T029
29. **Wave 4 — 002 · Web application protection** (1): T021 ⚠001,003,004,005
30. **Wave 4 — 003 · Secure administration and documentation** (2): T020, T023
31. **Wave 4 — 004 · Monitoring and incident response** (1): T033 ⚠003
32. **Wave 4 — 005 · Updates, backup and recovery** (2): T026, T046
33. **Wave 4 — 006 · Setup wizard and configuration API** (1): T054 ⚠003,007
34. **Wave 4 — 007 · Docker distribution and installation variants** (1): T012
35. **Wave 4 — 008 · Rule updates** (1): T027
36. **Wave 4 — 009 · Consolidation** (3): T028, T042 ⚠003,004, T048 ⚠005
37. **Wave 5 — 001 · Appliance installation and isolation** (4): T021, T024, T027, T030
38. **Wave 5 — 002 · Web application protection** (1): T023 ⚠003
39. **Wave 5 — 003 · Secure administration and documentation** (1): T024
40. **Wave 5 — 004 · Monitoring and incident response** (1): T034
41. **Wave 5 — 005 · Updates, backup and recovery** (2): T027, T047
42. **Wave 5 — 006 · Setup wizard and configuration API** (2): T055 ⚠007, T056
43. **Wave 5 — 007 · Docker distribution and installation variants** (1): T013 ⚠003,006
44. **Wave 5 — 008 · Rule updates** (1): T028
45. **Wave 5 — 009 · Consolidation** (2): T029, T051
46. **Wave 6 — 001 · Appliance installation and isolation** (1): T031
47. **Wave 6 — 002 · Web application protection** (1): T024
48. **Wave 6 — 003 · Secure administration and documentation** (3): T040, T043, T046
49. **Wave 6 — 004 · Monitoring and incident response** (1): T035
50. **Wave 6 — 005 · Updates, backup and recovery** (2): T031, T048
51. **Wave 6 — 006 · Setup wizard and configuration API** (2): T057, T058
52. **Wave 6 — 007 · Docker distribution and installation variants** (1): T014
53. **Wave 6 — 008 · Rule updates** (1): T029
54. **Wave 6 — 009 · Consolidation** (1): T030 ⚠005,008
55. **Wave 7 — 001 · Appliance installation and isolation** (1): T032
56. **Wave 7 — 002 · Web application protection** (1): T025
57. **Wave 7 — 003 · Secure administration and documentation** (3): T041, T044, T047
58. **Wave 7 — 004 · Monitoring and incident response** (1): T036
59. **Wave 7 — 005 · Updates, backup and recovery** (1): T032
60. **Wave 7 — 006 · Setup wizard and configuration API** (1): T059
61. **Wave 7 — 007 · Docker distribution and installation variants** (1): T015 ⚠004
62. **Wave 7 — 008 · Rule updates** (1): T030
63. **Wave 7 — 009 · Consolidation** (1): T033
64. **Wave 8 — 001 · Appliance installation and isolation** (1): T033
65. **Wave 8 — 002 · Web application protection** (1): T026
66. **Wave 8 — 003 · Secure administration and documentation** (3): T042, T045, T048
67. **Wave 8 — 004 · Monitoring and incident response** (2): T037, T038
68. **Wave 8 — 005 · Updates, backup and recovery** (1): T033
69. **Wave 8 — 006 · Setup wizard and configuration API** (1): T060
70. **Wave 8 — 007 · Docker distribution and installation variants** (1): T016
71. **Wave 8 — 008 · Rule updates** (1): T031 ⚠003,006
72. **Wave 8 — 009 · Consolidation** (1): T034
73. **Wave 9 — 001 · Appliance installation and isolation** (1): T034 ⚠003
74. **Wave 9 — 002 · Web application protection** (2): T027, T028
75. **Wave 9 — 003 · Secure administration and documentation** (1): T049
76. **Wave 9 — 004 · Monitoring and incident response** (1): T039
77. **Wave 9 — 005 · Updates, backup and recovery** (1): T037
78. **Wave 9 — 006 · Setup wizard and configuration API** (1): T061
79. **Wave 9 — 007 · Docker distribution and installation variants** (1): T017 ⚠001,003,004,005
80. **Wave 9 — 008 · Rule updates** (1): T032
81. **Wave 9 — 009 · Consolidation** (1): T035
82. **Wave 10 — 001 · Appliance installation and isolation** (1): T035 ⚠002,005
83. **Wave 10 — 002 · Web application protection** (1): T029
84. **Wave 10 — 003 · Secure administration and documentation** (1): T050 ⚠001,002,004,005
85. **Wave 10 — 004 · Monitoring and incident response** (1): T040
86. **Wave 10 — 005 · Updates, backup and recovery** (1): T038
87. **Wave 10 — 006 · Setup wizard and configuration API** (1): T062
88. **Wave 10 — 007 · Docker distribution and installation variants** (1): T018
89. **Wave 10 — 008 · Rule updates** (1): T033 ⚠006
90. **Wave 10 — 009 · Consolidation** (1): T036
91. **Wave 11 — 001 · Appliance installation and isolation** (1): T036
92. **Wave 11 — 002 · Web application protection** (1): T030
93. **Wave 11 — 003 · Secure administration and documentation** (1): T051
94. **Wave 11 — 004 · Monitoring and incident response** (1): T041
95. **Wave 11 — 005 · Updates, backup and recovery** (1): T039
96. **Wave 11 — 007 · Docker distribution and installation variants** (1): T019 ⚠002
97. **Wave 11 — 008 · Rule updates** (1): T034
98. **Wave 11 — 009 · Consolidation** (2): T037 ⚠004,006,008, T043
99. **Wave 12 — 001 · Appliance installation and isolation** (1): T037
100. **Wave 12 — 002 · Web application protection** (1): T031
101. **Wave 12 — 003 · Secure administration and documentation** (1): T052
102. **Wave 12 — 004 · Monitoring and incident response** (1): T042
103. **Wave 12 — 005 · Updates, backup and recovery** (1): T049 ⚠003
104. **Wave 12 — 007 · Docker distribution and installation variants** (1): T020
105. **Wave 12 — 008 · Rule updates** (1): T035
106. **Wave 12 — 009 · Consolidation** (1): T052
107. **Wave 13 — 001 · Appliance installation and isolation** (2): T038, T039
108. **Wave 13 — 002 · Web application protection** (1): T032
109. **Wave 13 — 003 · Secure administration and documentation** (2): T053, T054
110. **Wave 13 — 005 · Updates, backup and recovery** (1): T050
111. **Wave 13 — 007 · Docker distribution and installation variants** (1): T021
112. **Wave 13 — 008 · Rule updates** (1): T036
113. **Wave 13 — 009 · Consolidation** (2): T053, T054
114. **Wave 14 — 001 · Appliance installation and isolation** (1): T040
115. **Wave 14 — 003 · Secure administration and documentation** (1): T055
116. **Wave 14 — 005 · Updates, backup and recovery** (2): T051, T052
117. **Wave 14 — 007 · Docker distribution and installation variants** (1): T022 ⚠005
118. **Wave 14 — 008 · Rule updates** (1): T037 ⚠004
119. **Wave 14 — 009 · Consolidation** (1): T055
120. **Wave 15 — 001 · Appliance installation and isolation** (1): T041
121. **Wave 15 — 003 · Secure administration and documentation** (1): T056
122. **Wave 15 — 005 · Updates, backup and recovery** (1): T053
123. **Wave 15 — 007 · Docker distribution and installation variants** (1): T023
124. **Wave 15 — 008 · Rule updates** (1): T038
125. **Wave 15 — 009 · Consolidation** (2): T056, T057
126. **Wave 16 — 001 · Appliance installation and isolation** (1): T042
127. **Wave 16 — 003 · Secure administration and documentation** (1): T057
128. **Wave 16 — 005 · Updates, backup and recovery** (2): T054, T055
129. **Wave 16 — 007 · Docker distribution and installation variants** (1): T024 ⚠005
130. **Wave 16 — 008 · Rule updates** (1): T039 ⚠001,007
131. **Wave 16 — 009 · Consolidation** (1): T058
132. **Wave 17 — 001 · Appliance installation and isolation** (1): T043
133. **Wave 17 — 003 · Secure administration and documentation** (1): T058
134. **Wave 17 — 005 · Updates, backup and recovery** (1): T056
135. **Wave 17 — 007 · Docker distribution and installation variants** (1): T025
136. **Wave 17 — 008 · Rule updates** (1): T040
137. **Wave 17 — 009 · Consolidation** (1): T059
138. **Wave 18 — 005 · Updates, backup and recovery** (1): T057
139. **Wave 18 — 007 · Docker distribution and installation variants** (1): T026
140. **Wave 18 — 008 · Rule updates** (1): T041 ⚠004
141. **Wave 18 — 009 · Consolidation** (1): T060
142. **Wave 19 — 005 · Updates, backup and recovery** (1): T058
143. **Wave 19 — 007 · Docker distribution and installation variants** (1): T027
144. **Wave 19 — 008 · Rule updates** (1): T042
145. **Wave 19 — 009 · Consolidation** (1): T061
146. **Wave 20 — 005 · Updates, backup and recovery** (1): T059
147. **Wave 20 — 007 · Docker distribution and installation variants** (1): T028
148. **Wave 20 — 008 · Rule updates** (1): T043
149. **Wave 20 — 009 · Consolidation** (1): T062
150. **Wave 21 — 007 · Docker distribution and installation variants** (1): T029
151. **Wave 21 — 008 · Rule updates** (1): T044 ⚠005
152. **Wave 22 — 007 · Docker distribution and installation variants** (1): T030
153. **Wave 22 — 008 · Rule updates** (1): T045
154. **Wave 23 — 007 · Docker distribution and installation variants** (1): T031 ⚠003,006
155. **Wave 23 — 008 · Rule updates** (1): T046
156. **Wave 24 — 007 · Docker distribution and installation variants** (2): T032 ⚠006, T033
157. **Wave 24 — 008 · Rule updates** (2): T047, T048
158. **Wave 25 — 007 · Docker distribution and installation variants** (2): T034, T035
159. **Wave 25 — 008 · Rule updates** (1): T049
160. **Wave 26 — 007 · Docker distribution and installation variants** (1): T036
161. **Wave 26 — 008 · Rule updates** (2): T050, T051
162. **Wave 27 — 007 · Docker distribution and installation variants** (1): T037
163. **Wave 27 — 008 · Rule updates** (1): T052
164. **Wave 28 — 007 · Docker distribution and installation variants** (1): T038
165. **Wave 28 — 008 · Rule updates** (1): T053
166. **Wave 29 — 007 · Docker distribution and installation variants** (1): T039
167. **Wave 29 — 008 · Rule updates** (1): T054
168. **Wave 30 — 008 · Rule updates** (1): T055
169. **Wave 31 — 008 · Rule updates** (1): T056

## Per-feature completion index

A feature is done when every ID below is `[X]` in its `tasks.md`.
Order is sequential-list order, not task-number order.

- **001 · Appliance installation and isolation** (31): T004, T008, T012, T015, T017, T018, T019, T022, T025, T028, T020, T023, T026, T029, T021, T024, T027, T030, T031, T032, T033, T034, T035, T036, T037, T038, T039, T040, T041, T042, T043
- **002 · Web application protection** (19): T004, T009, T019, T020, T022, T015, T016, T017, T021, T023, T024, T025, T026, T027, T028, T029, T030, T031, T032
- **003 · Secure administration and documentation** (49): T004, T007, T009, T011, T012, T014, T018, T025, T028, T031, T034, T037, T005, T008, T015, T026, T029, T032, T035, T038, T017, T019, T022, T027, T030, T036, T039, T020, T023, T024, T040, T043, T046, T041, T044, T047, T042, T045, T048, T049, T050, T051, T052, T053, T054, T055, T056, T057, T058
- **004 · Monitoring and incident response** (30): T004, T008, T012, T017, T019, T022, T025, T027, T031, T005, T009, T013, T020, T023, T026, T028, T032, T006, T015, T029, T033, T034, T035, T036, T037, T038, T039, T040, T041, T042
- **005 · Updates, backup and recovery** (41): T004, T008, T012, T017, T021, T028, T035, T040, T043, T009, T013, T018, T029, T041, T044, T025, T030, T042, T045, T026, T046, T027, T047, T031, T048, T032, T033, T037, T038, T039, T049, T050, T051, T052, T053, T054, T055, T056, T057, T058, T059
- **006 · Setup wizard and configuration API** (15): T045, T049, T051, T050, T052, T053, T054, T055, T056, T057, T058, T059, T060, T061, T062
- **007 · Docker distribution and installation variants** (33): T001, T009, T002, T010, T011, T012, T013, T014, T015, T016, T017, T018, T019, T020, T021, T022, T023, T024, T025, T026, T027, T028, T029, T030, T031, T032, T033, T034, T035, T036, T037, T038, T039
- **008 · Rule updates** (44): T002, T006, T008, T010, T013, T015, T017, T019, T021, T024, T011, T022, T025, T026, T027, T028, T029, T030, T031, T032, T033, T034, T035, T036, T037, T038, T039, T040, T041, T042, T043, T044, T045, T046, T047, T048, T049, T050, T051, T052, T053, T054, T055, T056
- **009 · Consolidation** (44): T003, T006, T008, T010, T012, T021, T025, T032, T039, T045, T050, T013, T022, T026, T040, T046, T014, T023, T027, T041, T047, T028, T042, T048, T029, T051, T030, T033, T034, T035, T036, T037, T043, T052, T053, T054, T055, T056, T057, T058, T059, T060, T061, T062
