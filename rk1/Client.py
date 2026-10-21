import httpx
import pandas as pd
from pydantic import BaseModel, ConfigDict, Field
from typing import Optional


class IdentificationRow(BaseModel):
    model_config = ConfigDict(populate_by_name=True)
    id: int
    title: Optional[str] = Field(default=None, alias="Title")
    category: Optional[str] = Field(default=None, alias="Category")
    attack_type: Optional[str] = Field(default=None, alias="Attack Type")


class AttackDescriptionRow(BaseModel):
    model_config = ConfigDict(populate_by_name=True)
    id: int
    scenario_description: Optional[str] = Field(default=None, alias="Scenario Description")
    attack_steps: Optional[str] = Field(default=None, alias="Attack Steps")
    tools_used: Optional[str] = Field(default=None, alias="Tools Used")


class TargetVulnerabilityRow(BaseModel):
    model_config = ConfigDict(populate_by_name=True)
    id: int
    target_type: Optional[str] = Field(default=None, alias="Target Type")
    vulnerability: Optional[str] = Field(default=None, alias="Vulnerability")
    mitre_technique: Optional[str] = Field(default=None, alias="MITRE Technique")


class ImpactProtectionRow(BaseModel):
    model_config = ConfigDict(populate_by_name=True)
    id: int
    impact: Optional[str] = Field(default=None, alias="Impact")
    detection_method: Optional[str] = Field(default=None, alias="Detection Method")
    solution: Optional[str] = Field(default=None, alias="Solution")


class MetadataRow(BaseModel):
    model_config = ConfigDict(populate_by_name=True)
    id: int
    tags: Optional[str] = Field(default=None, alias="Tags")
    source: Optional[str] = Field(default=None, alias="Source")


class APIClient:
    def __init__(self, base_url, login, password, timeout=30.0):
        self.base_url = base_url
        self.login = login
        self.password = password
        self.timeout = timeout
        self.client = None

    def __enter__(self):
        self.client = httpx.Client(
            base_url=self.base_url,
            auth=(self.login, self.password),
            timeout=self.timeout,
        )
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.client.close()

    def _get_json(self, path):
        try:
            r = self.client.get(path)
        except httpx.TimeoutException:
            raise RuntimeError(f"Таймаут: {path}")
        except httpx.RequestError as e:
            raise RuntimeError(f"Ошибка запроса: {path}: {e}")

        if r.status_code == 401:
            raise RuntimeError("401: неверный логин или пароль")
        if r.status_code == 403:
            raise RuntimeError("403: доступ запрещён")
        if r.status_code == 404:
            raise RuntimeError(f"404: {path}")
        if r.status_code >= 500:
            raise RuntimeError(f"{r.status_code}: ошибка сервера")

        return r.json()

    def _fetch(self, path, model):
        return [model.model_validate(row) for row in self._get_json(path)]

    def fetch_all(self):
        frames = []

        for path, model in [
            ("/api/identification", IdentificationRow),
            ("/api/attack_description", AttackDescriptionRow),
            ("/api/target_vulnerability", TargetVulnerabilityRow),
            ("/api/impact_protection", ImpactProtectionRow),
            ("/api/metadata", MetadataRow),
        ]:
            rows = self._fetch(path, model)
            df = pd.DataFrame([row.model_dump(by_alias=True) for row in rows])
            print(f"{path}: {len(df)} строк")
            frames.append(df)

        merged = frames[0]
        for df in frames[1:]:
            merged = merged.merge(df, on="id", how="inner")

        return merged.sort_values("id").reset_index(drop=True)


def main():
    with APIClient("http://193.233.171.205:8000", "student", "student_pass", timeout=60.0) as api:
        df = api.fetch_all()

    df.to_csv("sql_injections_merged.csv", index=False, encoding="utf-8-sig")
    print(f"\nОбъединено: {len(df)} строк, {len(df.columns)} столбцов")
    print("Сохранено: sql_injections_merged.csv")


if __name__ == "__main__":
    main()