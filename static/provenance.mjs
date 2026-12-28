"""Small, testable browser module for dataset provenance presentation."""

export function renderDatasetProvenance(provenance, formatNumber, documentRef = document) {
    if (!provenance || typeof formatNumber !== "function") {
        return false;
    }

    const elements = {
        digest: documentRef.querySelector("#provenanceDigest"),
        datasetClass: documentRef.querySelector("#provenanceClass"),
        schema: documentRef.querySelector("#provenanceSchema"),
        rows: documentRef.querySelector("#provenanceRows"),
        zones: documentRef.querySelector("#provenanceZones"),
        period: documentRef.querySelector("#provenancePeriod"),
        description: documentRef.querySelector("#provenanceDescription"),
    };

    if (Object.values(elements).some((element) => element === null)) {
        return false;
    }

    elements.digest.textContent = provenance.fingerprint.value;
    elements.datasetClass.textContent = provenance.dataset_class.replaceAll("_", " ");
    elements.schema.textContent = provenance.schema_version;
    elements.rows.textContent = formatNumber(provenance.observation_count);
    elements.zones.textContent = formatNumber(provenance.zone_count);
    elements.period.textContent = (provenance.period.first || "—")
        + " to "
        + (provenance.period.latest || "—");
    elements.description.textContent = provenance.source_description;
    return true;
}

export async function copyDatasetFingerprint(provenance, liveRegion, clipboard = navigator.clipboard) {
    const fingerprint = provenance?.fingerprint?.value;
    if (!fingerprint || !liveRegion) {
        return false;
    }

    try {
        await clipboard.writeText(fingerprint);
        liveRegion.textContent = "Dataset SHA-256 fingerprint copied.";
        return true;
    } catch {
        liveRegion.textContent = "Clipboard access is unavailable. Select and copy the fingerprint manually.";
        return false;
    }
}
