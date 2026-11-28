# E2E report

- When: 2026-11-28 13:01:13 WIB
- Result: PASS (28/28 checks)
- Sources: live npm registry, live GitHub API

| check | result | detail |
|---|---|---|
| a project with blocked packages: exit code 1 | pass |  |
| checks the 8 dependencies, and not the devDependency | pass | ['@grafana/ui', '@tanstack/react-table', '@wordpress/components', 'ag-grid-enterprise', 'cmdk', 'date-fns', 'jszip', 'sonner'] |
| the result says it is not ok | pass |  |
| @grafana/ui: reported license equals a direct npm request | pass | Apache-2.0 / Apache-2.0 |
| @tanstack/react-table: reported license equals a direct npm request | pass | MIT / MIT |
| @wordpress/components: reported license equals a direct npm request | pass | GPL-2.0-or-later / GPL-2.0-or-later |
| ag-grid-enterprise: reported license equals a direct npm request | pass | Commercial / Commercial |
| cmdk: reported license equals a direct npm request | pass | MIT / MIT |
| date-fns: reported license equals a direct npm request | pass | MIT / MIT |
| jszip: reported license equals a direct npm request | pass | (MIT OR GPL-3.0-or-later) / (MIT OR GPL-3.0-or-later) |
| sonner: reported license equals a direct npm request | pass | MIT / MIT |
| sonner: ALLOW | pass | ALLOW;  |
| cmdk: ALLOW | pass | ALLOW; repository moved from pacocoursey/cmdk |
| date-fns: ALLOW | pass | ALLOW; GitHub detects no license on the repository. The package license applies |
| jszip: ALLOW | pass | ALLOW; a choice of licenses. Use it under MIT; GitHub detects no license on the repository. The package license applies |
| @tanstack/react-table: ALLOW | pass | ALLOW;  |
| @wordpress/components: BLOCK | pass | BLOCK; not on the allowed list |
| @grafana/ui: REVIEW | pass | REVIEW; the package says Apache-2.0, the repository says AGPL-3.0. Read the license text |
| ag-grid-enterprise: REVIEW | pass | REVIEW; not a standard license name. Read the license text |
| cmdk: the new repository name equals what GitHub answers for the old one | pass | dip/cmdk / dip/cmdk |
| date-fns: says GitHub detects no license | pass | NONE |
| jszip: says which side of the choice to use | pass | ['a choice of licenses. Use it under MIT', 'GitHub detects no license on the repository. The package license applies'] |
| @grafana/ui: names both licenses | pass | ['the package says Apache-2.0, the repository says AGPL-3.0. Read the license text'] |
| @wordpress/components: blocked with no repository request | pass |  |
| --dev adds the LGPL devDependency as BLOCK | pass | 9 |
| only allowed packages: exit code 0 and a table | pass | 2 of 2 allowed. |
| a package that is not on npm: REVIEW, exit code 1, no traceback | pass |  |
| a broken package.json: exit code 2, no traceback | pass |  |

## What the command reported

| verdict | package | version | npm | repository | repo license |
|---|---|---|---|---|---|
| REVIEW | @grafana/ui | 13.3.2 | Apache-2.0 | grafana/grafana | AGPL-3.0 |
| ALLOW | @tanstack/react-table | 9.3.1 | MIT | TanStack/table | MIT |
| BLOCK | @wordpress/components | 45.0.0 | GPL-2.0-or-later | - | - |
| REVIEW | ag-grid-enterprise | 36.3.0 | Commercial | - | - |
| ALLOW | cmdk | 1.1.1 | MIT | dip/cmdk | MIT |
| ALLOW | date-fns | 4.4.0 | MIT | date-fns/date-fns | NONE |
| ALLOW | jszip | 3.10.2 | (MIT OR GPL-3.0-or-later) | Stuk/jszip | NOASSERTION |
| ALLOW | sonner | 2.0.8 | MIT | emilkowalski/sonner | MIT |
