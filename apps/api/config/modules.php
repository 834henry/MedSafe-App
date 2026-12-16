<?php
// Modules are loaded in this order. Disable a module globally by removing it;
// enable/disable per site with feature flags.
return [
    'core'    => ['Auth', 'Sites', 'FeatureFlags', 'Audit', 'Sync'],
    'modules' => [
        'Annotation',        // Stage 1
        'Patients',          // Stage 2
        'Medications',
        'Reviews',
        'Dtp',
        'Interactions',      // Stage 3
        'Pharmacovigilance', // Stage 4
        'Messaging',         // Stage 5
        'Analytics',
        'AiGovernance',      // Stage 6
    ],
];
