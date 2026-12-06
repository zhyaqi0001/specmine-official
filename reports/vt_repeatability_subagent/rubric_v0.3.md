# Specification quality rubric v0.3

## 1. Assessment scope and procedure

Record the document identifier, original path, actual role and promised
scope. A document may serve multiple roles.

| Role | Expected purpose |
|---|---|
| Proposal | Problem, intended change, scope and affected capabilities. |
| Behavioral specification | Intended behavior, conditions and outcomes. |
| Design | Decisions, interfaces, constraints and relevant trade-offs. |
| Tasks | Actionable work and meaningful verification. |

Judge content and role rather than filename, length or template shape.
Do not require repetition across sections or companion documents.

Before scoring:
1. Establish current scope, deferred features and revision precedence.
2. Read connected requirements, definitions, examples and acceptance
   conditions together.
3. Follow relevant references before declaring information missing.
4. Record reading coverage, unreviewed dependencies and reviewer limitations.
5. Support judgments with source passages and explanations of materiality.

For long documents, map the structure and review connected feature groups.
Maintain a ledger of shared definitions, rules, thresholds and exceptions.
Compare them across groups before assigning whole-document judgments.

## 2. Scores and evidence

Score each applicable subitem separately.

| Score | Meaning |
|---|---|
| 0 | Demonstrated severe deficiency under the category-specific anchor. |
| 1 | A demonstrated material deficiency remains. |
| 2 | Sufficient evidence supports the applicable obligations in scope. |
| U | Insufficient evidence to judge; identify the missing evidence. |
| NA | Inapplicable to the declared role and scope; explain why. |

A material issue can change implementation, acceptance or interpretation
of an in-scope obligation. Identify the obligation and consequence.

For each subitem, record:
- Score and assessment scope.
- Supporting or limiting source passages.
- Explanation connecting evidence to the anchor.
- Reading coverage, dependencies and uncertainty.

A score of 2 does not establish implementation correctness or absence
of all defects. Missing evidence is not automatically a defect.
Use U when unavailable or unreviewed evidence prevents judgment.
Use NA for inapplicability, never as a substitute for 2.

Do not calculate category averages or an overall quality score.

## 3. Clarity — Cl

Question: can readers determine the intended meaning without materially
different interpretations?

### Subitems

- Cl1 — Terms and references: names, terminology, pronouns and references
  have recoverable meanings.
- Cl2 — Behavioral interpretation: actors, conditions, actions, outcomes
  and boundaries are understandable.

### Anchors

| Score | Rule |
|---|---|
| 0 | The meaning of a central obligation cannot be determined. |
| 1 | A material term, reference, condition or outcome is ambiguous. |
| 2 | Applicable meanings are sufficiently stable and recoverable. |

### Application rules

Missing repetition or an overview section is not itself a clarity defect.
Mixed languages are not inherently unclear. Identify a concrete ambiguity;
record reviewer-language limitations separately.

Distinguish:
- Missing cases: completeness.
- Incompatible applicable statements: consistency.
- Missing evaluation conditions: verifiability.
- Generic rather than concrete detail: specificity.

One issue may affect multiple categories, but each deduction requires
its own explanation.

## 4. Completeness for purpose — Co

Question: does the document cover what it promises at the detail
appropriate to its role?

### Subitems

- Co1 — Core scope: central promised capabilities or decisions have
  usable contracts.
- Co2 — Material cases and dependencies: relevant alternatives, failures,
  interfaces and inherited requirements are covered or appropriately
  delegated.

### Anchors

| Score | Rule |
|---|---|
| 0 | A central promised capability has no usable contract. |
| 1 | A named material in-scope case, field or decision is missing or unresolved. |
| 2 | Core scope and material cases are sufficiently covered for the role. |

### Application rules

Explain why missing information matters to the promised scope.
Do not impose a generic checklist or require a separate scenario for
every item when shared rules already define its behavior.

Optional enhancements, deferred features and open implementation choices
do not automatically lower completeness.

Explicit delegation can satisfy completeness at the document's role level.
Do not assume an unreviewed dependency supplies missing information.
Use U where an essential unreviewed dependency prevents assessment.

## 5. Verifiability — V

Question: can applicable obligations be checked through observable
outcomes and sufficiently defined evaluation conditions?

### Subitems

- V1 — Observable outcomes: satisfaction and violation of core obligations
  can be distinguished.
- V2 — Evaluation conditions: inputs, environment, thresholds and judgment
  procedures are sufficiently defined where they affect the result.

### Anchors

| Score | Rule |
|---|---|
| 0 | No usable observable check exists for central applicable obligations. |
| 1 | Some checks are possible, but a material outcome or evaluation condition is underspecified. |
| 2 | Applicable obligations support usable observable checks with sufficient evaluation conditions. |

### Application rules

Identify the obligation, observable outcome and any missing evaluation rule.

Written tests and acceptance headings are not mandatory. Missing or
unexecuted tests do not establish that the text is unverifiable.
Record test execution and implementation evidence separately.

Numbers alone do not establish verifiability.
Qualitative human evaluation is acceptable when its criteria and procedure
support a usable judgment.

Use U if essential definitions or evaluation information are unreviewed.
Use NA only when no applicable obligation exists under the declared scope.

## 6. Consistency — K

Question: do applicable statements agree under the same conditions?

### Subitems

- K1 — Segment consistency: agreement within each reviewed segment or
  connected feature group. Record one score per assessed group.
- K2 — Whole-document consistency: agreement within and between all
  segments of the complete document.
- K3 — Cross-document consistency: agreement among related documents
  in an explicitly defined bundle.

### Anchors

| Score | Rule |
|---|---|
| 0 | Applicable obligations require incompatible outcomes under the same condition, without resolving precedence. |
| 1 | A material discrepancy requires reconciliation, but incompatibility is not established. |
| 2 | No material inconsistency was found within the assessed scope. |

### Evidence requirements

For 0:
- Quote both obligations.
- Describe a concrete condition in which both apply.
- Explain the incompatible outcomes.
- Check exceptions, revision authority and precedence.

For 1, identify the discrepant statements and clarification needed.
Unclear naming alone does not establish inconsistency.

### Scope rules

K2 is a separate judgment, not an average of K1 scores.
Individually consistent segments can conflict with each other.
Use K2=U until the complete document and cross-segment relationships
have been reviewed.

K1 may be omitted as redundant after full review; record that decision.

For K3, identify the documents and relationships assessed.
Use NA if no cross-document relationship applies, or U if an applicable
relationship cannot be assessed.

Superseded statements are not automatically contradictions.
Directory proximity does not establish shared authority.

## 7. Specificity — S

Question: how concretely does the text describe its domain and this project?

### Subitems

- S1 — Domain specificity: concrete domain entities, operations,
  interfaces and constraints.
- S2 — Project specificity: concrete choices, behaviors and constraints
  tied to this product or change.

### Anchors

Apply separately at domain and project levels.

| Score | Rule |
|---|---|
| 0 | Relevant statements remain generic aspirations or unfilled placeholders. |
| 1 | Some concrete detail exists, but central statements remain generic at the assessed level. |
| 2 | Concrete detail sufficiently characterizes applicable obligations at the assessed level. |

### Application rules

Specificity differs from clarity: technical detail can be ambiguous.
Specificity differs from precision: a concrete requirement may still
lack a threshold or evaluation rule.

A missing component overview does not itself reduce specificity.
Specificity does not establish originality or correctness.
Copied content can be project-specific; assess duplication separately.

## 8. Traceability — T

Question: can substantive connections among obligations and related
material be recovered?

### Subitems

- T1 — Internal traceability: connections within the document among
  behavior, rationale, acceptance, decisions or implementation targets.
- T2 — Cross-artifact traceability: connections to companion specifications,
  tests, code or other relevant artifacts.

### Anchors

| Score | Rule |
|---|---|
| 0 | No recoverable relevant connection exists within the declared scope. |
| 1 | Relevant connections are implicit, incomplete or materially ambiguous. |
| 2 | Explicit substantive connections support navigation between related obligations and material. |

### Application rules

Define which relationships matter for the document's role.
Do not require every document to link to every artifact type.
Rationale links are not mandatory when other substantive links suffice.
Numeric IDs and headings alone are neither necessary nor sufficient.

Do not assume that a companion document contains links.
Absent links can be scored when relevance and scope are established.
Use U when essential evidence needed to assess a connection is unavailable.
Use NA when no relationship of the assessed type is applicable.

For T2, separately record:
- Whether links are present and targets identifiable.
- Whether targets were inspected.
- Whether inspected targets support the stated relationship.

An explicit link can establish textual traceability without proving
implementation. Do not describe uninspected links as verified relationships.

## 9. Reporting

Report document-level subitem scores with evidence and assessment scope.
Feature-group findings support document judgments but are not mechanically
averaged.

Report K3 separately for the defined bundle of related files.
Other bundle-level observations may be described without numeric scores.
Do not infer repository-wide quality from a selected bundle.

Keep scores separate from reading coverage, uncertainty and dependency
status. Report numeric denominators, U and NA separately for each subitem.
Do not average overlapping scores or calculate an overall ranking.
