/* Dataset provenance presentation helpers shared by the dashboard. */
(function (root) {
    "use strict";

    function renderDatasetProvenance(provenance, formatNumber, documentRef) {
        var documentObject = documentRef || root.document;
        if (!provenance || typeof formatNumber !== "function") {
            return false;
        }

        var elements = {
            digest: documentObject.querySelector("#provenanceDigest"),
            datasetClass: documentObject.querySelector("#provenanceClass"),
            schema: documentObject.querySelector("#provenanceSchema"),
            rows: documentObject.querySelector("#provenanceRows"),
            zones: documentObject.querySelector("#provenanceZones"),
            period: documentObject.querySelector("#provenancePeriod"),
            description: documentObject.querySelector("#provenanceDescription")
        };

        var names = Object.keys(elements);
        for (var index = 0; index < names.length; index += 1) {
            if (!elements[names[index]]) {
                return false;
            }
        }

        elements.digest.textContent = provenance.fingerprint.value;
        elements.datasetClass.textContent = provenance.dataset_class.replace(/_/g, " ");
        elements.schema.textContent = provenance.schema_version;
        elements.rows.textContent = formatNumber(provenance.observation_count);
        elements.zones.textContent = formatNumber(provenance.zone_count);
        elements.period.textContent = (provenance.period.first || "—")
            + " to "
            + (provenance.period.latest || "—");
        elements.description.textContent = provenance.source_description;
        return true;
    }

    function copyDatasetFingerprint(provenance, liveRegion, clipboard) {
        var fingerprint = provenance && provenance.fingerprint && provenance.fingerprint.value;
        var clipboardApi = clipboard || (root.navigator && root.navigator.clipboard);

        if (!fingerprint || !liveRegion) {
            return false;
        }
        if (!clipboardApi || typeof clipboardApi.writeText !== "function") {
            liveRegion.textContent = "Clipboard access is unavailable. Select and copy the fingerprint manually.";
            return false;
        }

        clipboardApi.writeText(fingerprint).then(function () {
            liveRegion.textContent = "Dataset SHA-256 fingerprint copied.";
        }).catch(function () {
            liveRegion.textContent = "Clipboard access is unavailable. Select and copy the fingerprint manually.";
        });
        return true;
    }

    root.CrimeDatasetProvenance = Object.freeze({
        renderDatasetProvenance: renderDatasetProvenance,
        copyDatasetFingerprint: copyDatasetFingerprint
    });
}(window));
