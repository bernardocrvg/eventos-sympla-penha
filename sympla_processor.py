#!/usr/bin/env python3
"""
Consulta a API pública do Sympla, reconhece os eventos configurados
e gera o arquivo events-data.json.
"""

import html
import json
import os
import re
import sys
from datetime import datetime, timezone
from typing import Any

import requests


class SymplaProcessor:
    API_BASE_URL = "https://api.sympla.com.br/public/v1.5.1"
    MAX_PAGES = 20

    CATEGORIES = (
        "penha",
        "outras",
        "geral",
        "noivos",
    )

    def __init__(self) -> None:
        self.api_key = os.getenv("SYMPLA_API_KEY")

        if not self.api_key:
            raise RuntimeError(
                "SYMPLA_API_KEY não encontrada. "
                "Configure a chave nos Secrets do repositório."
            )

        self.headers = {
            "S_TOKEN": self.api_key,
            "User-Agent": "eventos-sympla-penha/3.0",
            "Accept": "application/json",
        }

    @staticmethod
    def classify_event(title: str) -> str | None:
        """
        Classifica os eventos nas quatro categorias disponíveis.

        penha:
            Curso de Pais e Padrinhos com "na Basílica".

        outras:
            Curso de Pais e Padrinhos com "fora da Basílica".

        geral:
            Curso de Pais e Padrinhos sem distinção de local.

        noivos:
            Curso de Noivos.
        """

        normalized = title.casefold().strip()

        noivos_patterns = (
            "curso de noivos",
            "curso para noivos",
            "curso online de noivos",
        )

        if any(pattern in normalized for pattern in noivos_patterns):
            return "noivos"

        pais_patterns = (
            "curso online de pais e padrinhos",
            "curso de pais e padrinhos",
            "pais e padrinhos",
        )

        if not any(pattern in normalized for pattern in pais_patterns):
            return None

        if (
            "fora da basílica" in normalized
            or "fora da basilica" in normalized
        ):
            return "outras"

        if (
            "na basílica" in normalized
            or "na basilica" in normalized
        ):
            return "penha"

        # Curso de Pais e Padrinhos sem distinção de local.
        return "geral"

    @staticmethod
    def parse_event_date(
        event_info: dict[str, Any],
        title: str,
    ) -> datetime | None:
        date_fields = (
            "start_date",
            "date",
            "event_date",
            "start_time",
            "begin_date",
        )

        for field in date_fields:
            value = event_info.get(field)

            if not value:
                continue

            raw_value = str(value).strip()

            # Datas ISO retornadas pela API.
            try:
                return datetime.fromisoformat(
                    raw_value.replace("Z", "+00:00")
                )
            except ValueError:
                pass

            date_formats = (
                "%Y-%m-%d",
                "%Y-%m-%d %H:%M:%S",
                "%d/%m/%Y",
                "%d-%m-%Y",
            )

            for date_format in date_formats:
                try:
                    return datetime.strptime(
                        raw_value[:19],
                        date_format,
                    )
                except ValueError:
                    continue

        # Como alternativa, procura a data no título.
        match = re.search(
            r"(\d{2})/(\d{2})/(\d{4})",
            title,
        )

        if not match:
            return None

        try:
            return datetime.strptime(
                match.group(0),
                "%d/%m/%Y",
            )
        except ValueError:
            return None

    @staticmethod
    def determine_display_time(
        category: str,
        weekday: str,
    ) -> str:
        if category == "noivos":
            return "14:00"

        if category == "penha":
            return "15:00" if weekday == "Dom" else "11:00"

        # Outras igrejas e categoria geral.
        return "14:00" if weekday == "Dom" else "11:00"

    def fetch_all_events(self) -> list[dict[str, Any]]:
        processed_events: list[dict[str, Any]] = []

        weekday_names = {
            "Sun": "Dom",
            "Mon": "Seg",
            "Tue": "Ter",
            "Wed": "Qua",
            "Thu": "Qui",
            "Fri": "Sex",
            "Sat": "Sáb",
        }

        today = datetime.now().date()

        for page in range(1, self.MAX_PAGES + 1):
            print(f"Buscando página {page} do Sympla...")

            response = requests.get(
                f"{self.API_BASE_URL}/events",
                headers=self.headers,
                params={
                    "page": page,
                    "page_size": 100,
                    "published": "true",
                },
                timeout=30,
            )

            if response.status_code == 401:
                raise RuntimeError("A chave da API do Sympla é inválida.")

            if response.status_code == 403:
                raise RuntimeError(
                    "A chave da API não possui permissão para consultar os eventos."
                )

            response.raise_for_status()

            payload = response.json()

            if not isinstance(payload, dict):
                print("Resposta inesperada da API.")
                break

            page_items = payload.get("data", [])

            if not page_items:
                print("Fim da paginação.")
                break

            for event_info in page_items:
                if not isinstance(event_info, dict):
                    continue

                title = (
                    event_info.get("name")
                    or event_info.get("title")
                    or event_info.get("event_name")
                    or ""
                )

                if not title:
                    continue

                category = self.classify_event(title)

                if not category:
                    continue

                event_date = self.parse_event_date(
                    event_info,
                    title,
                )

                if not event_date:
                    print(f"Evento sem data reconhecida: {title}")
                    continue

                if event_date.date() < today:
                    continue

                weekday = weekday_names.get(
                    event_date.strftime("%a"),
                    "",
                )

                event_id = str(event_info.get("id") or "")

                event_url = (
                    event_info.get("url")
                    or event_info.get("public_url")
                    or event_info.get("link")
                    or (
                        f"https://www.sympla.com.br/evento/{event_id}"
                        if event_id
                        else "#"
                    )
                )

                processed_events.append(
                    {
                        "id": (
                            event_id
                            or f"evento-{event_date:%Y%m%d}-{category}"
                        ),
                        "title": title.strip(),
                        "date": event_date.strftime("%d/%m/%Y"),
                        "time": self.determine_display_time(
                            category,
                            weekday,
                        ),
                        "day_of_week": weekday,
                        "sympla_url": event_url,
                        "event_type": category,
                        "full_date_time": event_date.isoformat(),
                        "created_at": datetime.now(
                            timezone.utc
                        ).isoformat(),
                    }
                )

        # Evita eventos duplicados caso a API repita itens.
        unique_events: dict[str, dict[str, Any]] = {}

        for event in processed_events:
            event_key = str(event["id"])
            unique_events[event_key] = event

        return list(unique_events.values())

    @staticmethod
    def generate_html_fragment(
        events: list[dict[str, Any]],
    ) -> str:
        if not events:
            return (
                '<div class="empty-state">'
                "Nenhum evento disponível no momento."
                "</div>"
            )

        month_names = (
            "",
            "JANEIRO",
            "FEVEREIRO",
            "MARÇO",
            "ABRIL",
            "MAIO",
            "JUNHO",
            "JULHO",
            "AGOSTO",
            "SETEMBRO",
            "OUTUBRO",
            "NOVEMBRO",
            "DEZEMBRO",
        )

        weekday_names = {
            "Dom": "DOMINGO",
            "Seg": "SEGUNDA-FEIRA",
            "Ter": "TERÇA-FEIRA",
            "Qua": "QUARTA-FEIRA",
            "Qui": "QUINTA-FEIRA",
            "Sex": "SEXTA-FEIRA",
            "Sáb": "SÁBADO",
        }

        events_by_month: dict[
            tuple[int, int],
            list[dict[str, Any]],
        ] = {}

        sorted_events = sorted(
            events,
            key=lambda event: event["full_date_time"],
        )

        for event in sorted_events:
            event_date = datetime.fromisoformat(
                event["full_date_time"]
            )

            month_key = (
                event_date.year,
                event_date.month,
            )

            events_by_month.setdefault(
                month_key,
                [],
            ).append(event)

        output: list[str] = []

        for (
            year,
            month,
        ), month_events in sorted(events_by_month.items()):
            output.append(
                '<section class="month-section">'
                f"<h2>{month_names[month]}/{year}</h2>"
                '<div class="event-list">'
            )

            for event in month_events:
                weekday = weekday_names.get(
                    event["day_of_week"],
                    event["day_of_week"],
                )

                label = f'{event["date"]} ({weekday})'

                output.append(
                    '<a class="event-button" '
                    f'href="{html.escape(str(event["sympla_url"]), quote=True)}" '
                    'target="_blank" '
                    'rel="noopener noreferrer">'
                    f"{html.escape(label)}"
                    "</a>"
                )

            output.append("</div></section>")

        return "".join(output)

    def process_all_events(self) -> dict[str, Any]:
        all_events = self.fetch_all_events()

        result: dict[str, Any] = {}

        for category in self.CATEGORIES:
            category_events = [
                event
                for event in all_events
                if event["event_type"] == category
            ]

            result[f"{category}_events"] = category_events
            result[f"{category}_events_count"] = len(
                category_events
            )
            result[f"html_{category}"] = (
                self.generate_html_fragment(
                    category_events
                )
            )

        now = datetime.now(timezone.utc)

        result["total_events"] = len(all_events)
        result["last_update"] = now.isoformat()
        result["generated_at"] = now.strftime(
            "%d/%m/%Y às %H:%M UTC"
        )

        return result


def main() -> int:
    try:
        processor = SymplaProcessor()
        result = processor.process_all_events()

        with open(
            "events-data.json",
            "w",
            encoding="utf-8",
        ) as file:
            json.dump(
                result,
                file,
                ensure_ascii=False,
                indent=2,
            )

        print(
            f"Processamento concluído: "
            f"{result['total_events']} eventos."
        )

        for category in SymplaProcessor.CATEGORIES:
            print(
                f"{category}: "
                f"{result[f'{category}_events_count']} eventos"
            )

        return 0

    except Exception as error:
        print(
            f"Erro ao processar eventos: {error}",
            file=sys.stderr,
        )
        return 1


if __name__ == "__main__":
    raise SystemExit(main())