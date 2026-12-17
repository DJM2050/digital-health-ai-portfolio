from project_31_devsecops_supply_chain.sbom import build_sbom,scan_secrets
def test_sbom_is_deterministic(tmp_path):
 p=tmp_path/"req.txt";p.write_text("fastapi>=0.1\nhttpx==1.0\n# comment\n")
 a=build_sbom(p);assert [x["name"] for x in a["components"]]==["fastapi","httpx"]
def test_secret_pattern_scan(tmp_path):
 assignment=("api_"+"key")+" = \""+("this-is-a-fake-"+"secret-value")+"\"\n"
 (tmp_path/"app.py").write_text(assignment)
 assert scan_secrets(tmp_path)
def test_scan_ignores_non_text_and_example_token(tmp_path):
 (tmp_path/"x.txt").write_text('token = "benchmark-token"\n')
 assert scan_secrets(tmp_path)==[]
