# Metadata catalog CSVs

This file describes the columns in each CSV under this directory.

---

## `ratings.csv`

**country / country_code:** The country associated with the rating.

**rating_body:** The rating authority or board responsible for assigning the rating.

**rating_code:** The internal code used to identify the rating.

**rating_label:** The rating value or classification label.

**alternate_rating_label:** Alternative labels or names used for the same rating value or classification.

**criteria_label:** An advisory, content descriptor, or reason associated with the rating.

**definition:** A description of the corresponding rating or criterion. If `rating_label` is populated in a row, the definition applies to the rating label. Otherwise, if `criteria_label` is populated, the definition applies to the criterion.

---

## `asset_types.csv`

**code:** The internal asset-type code (URI fragment, e.g. `1.1.1`).

**label:** The English preferred label for the asset type.

**alternate_label:** Alternative English names for the same asset type, if any.

**definition:** A description of what the asset type represents.

---

## `identifier_types.csv`

**code:** The internal identifier-type code (URI fragment, e.g. `tmsid`).

**label:** The English preferred label for the identifier type.

**alternate_label:** Alternative English names or spellings for the same identifier type, if any.

---

## `segment_types.csv`

**code:** The internal segment/part-type code (URI fragment, e.g. `4.2`).

**label:** The English preferred label for the segment type.

**alternate_label:** Alternative English names for the same segment type, if any.

**definition:** A description of what the segment type represents.

---

## `genres.csv`

**code:** The internal genre code (URI fragment, e.g. `3.1.1`).

**label:** The English preferred label for the genre.

---

## `language_codes.csv`

**code:** The language code (ISO 639-1 or locale extension, e.g. `en`, `zh-CN`).

**label:** The English preferred name of the language.

---

## `country_codes.csv`

**code:** The ISO 3166 country code (e.g. `US`, `IN`).

**label:** The English preferred name of the country.

---

## `roles.csv`

**code:** The internal role code (URI fragment, e.g. `22.2`).

**label:** The English preferred label for the role.
