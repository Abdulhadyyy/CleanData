def test_normalized_key(clean):
    text = "id,name\n01,SARA\n02,sara\n03,Sara"
    opts = dict(keys=["name"], rules={"name": ["lower"]})
    result = clean(text, **opts)
    assert result["stats"]["duplicates"] == 2 and result["stats"]["remove"] == 0
    applied = clean(text, **opts, drop_duplicates=True, keep=[2])
    assert applied["stats"]["remove"] == 1 and applied["rows"][2]["duplicate_of"] == 1


def test_blank_key(clean):
    r = clean("id,name\n,Ann\n,John", keys=["id"], drop_duplicates=True)
    assert r["stats"]["duplicates"] == 0


def test_full_row(clean):
    r = clean("id,name\n1,Ann\n1,John\n1,Ann", drop_duplicates=True)
    assert r["stats"]["remove"] == 1
