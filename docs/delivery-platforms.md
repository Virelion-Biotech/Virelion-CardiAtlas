# Cardiac biotherapeutic delivery platforms

A delivery platform is an independently versioned technology/procedure record,
not a therapeutic payload. Its device, catheter, imaging system and procedure
can support multiple programmes, but compatibility must be recorded programme
by programme.

## Record model

The `delivery_platform` record captures:

- platform class and components;
- route, target tissue and target cell population (which may remain unknown);
- imaging guidance;
- spatial distribution, myocardial coverage and retention characterization;
- procedure risks/complications;
- payload compatibility;
- manufacturing, sterilization and reprocessing;
- regulatory events, linked programmes and source evidence.

A value of `not_reported` is not a negative measurement. An absent cell population,
coverage or retention value must not be converted to a default biological target
or a uniform-exposure assumption.

## BioCardia Helix + Heart3D example

The 2026-12-22 company filing/announcement reports a Baylor College of Medicine
preclinical cardiac gene-therapy collaboration using Helix transendocardial
delivery catheters and Heart3D fusion imaging, together with training and support.
The same update says Helix products were used in the CardiAMP procedure and
sterilization revalidation had been completed.

The source does not disclose the Baylor programme's gene-therapy payload,
spatial injection distribution, tissue coverage, retention, complication rates,
or therapeutic efficacy. It therefore remains a `company_reported` platform
record; it is not a validated delivery profile or efficacy record.

## Modelling handoff

HeartTwin may consume coordinate-resolved injection sites and measured
distribution/retention parameters after they exist. Until then, any relative
exposure field is a simulated research scenario with explicit assumptions. Do
not infer gene expression, EP change, contractile response or benefit from the
existence of a delivery catheter or imaging platform.
