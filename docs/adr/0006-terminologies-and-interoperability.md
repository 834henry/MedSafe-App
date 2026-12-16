# ADR-0006: Standard terminologies and FHIR-aligned naming

**Status:** Accepted

## Context
Scale-up needs integration with national systems and NAFDAC; research needs standard coding.

## Decision
Medicines: WHO ATC + Nigerian EML generic names. Diagnoses: ICD-10. Reactions: MedDRA (licence required). DTPs: Cipolle 7 categories + PCNE v9.1 causes. Internal entities use FHIR R4 resource vocabulary where one exists (MedicationStatement, DetectedIssue, AdverseEvent, Communication).

## Consequences
A FHIR interface and E2B(R3) ICSR export can be added later without remodelling.
