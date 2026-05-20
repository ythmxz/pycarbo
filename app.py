from __future__ import annotations

import os
from datetime import datetime
from typing import List, Optional

from calculator import InsulinCalculator
from config_manager import Config, ConfigManager
from history import HistoryRepository
from models import Record


class Console:
    @staticmethod
    def clear() -> None:
        os.system("cls" if os.name == "nt" else "clear")

    @staticmethod
    def pause(message: str = "Pressione ENTER para continuar...") -> None:
        input(message)


class InputHelper:
    @staticmethod
    def read_choice(
        prompt: str, min_value: int, max_value: int, default: Optional[int] = None
    ) -> Optional[int]:
        while True:
            raw = input(prompt).strip()
            if raw == "" and default is not None:
                return default
            if raw == "":
                return None
            if raw.isdigit():
                value = int(raw)
                if min_value <= value <= max_value:
                    return value
            print("Valor inválido.")

    @staticmethod
    def read_int(
        prompt: str,
        min_value: Optional[int] = None,
        max_value: Optional[int] = None,
        allow_empty: bool = False,
        default: Optional[int] = None,
    ) -> Optional[int]:
        while True:
            raw = input(prompt).strip()
            if raw == "" and default is not None:
                return default
            if raw == "" and allow_empty:
                return None
            if raw.isdigit():
                value = int(raw)
                if (min_value is None or value >= min_value) and (
                    max_value is None or value <= max_value
                ):
                    return value
            print("Valor inválido.")

    @staticmethod
    def read_float(
        prompt: str, allow_empty: bool = False, default: Optional[float] = None
    ) -> Optional[float]:
        while True:
            raw = input(prompt).strip().replace(",", ".")
            if raw == "" and default is not None:
                return default
            if raw == "" and allow_empty:
                return None
            try:
                return float(raw)
            except ValueError:
                print("Valor inválido.")


class RegistrationSession:
    def __init__(
        self,
        config: Config,
        calculator: InsulinCalculator,
        title: str,
        existing: Optional[Record] = None,
    ) -> None:
        self.config = config
        self.calculator = calculator
        self.title = title
        self.meal: Optional[str] = existing.meal if existing else None
        self.timing: Optional[str] = existing.timing if existing else None
        self.glucose: Optional[int] = existing.glucose if existing else None
        self.carbs: Optional[int] = existing.carbs if existing else None
        self.insulin_override: Optional[int] = (
            existing.insulin_override if existing else None
        )
        self.timestamp = existing.timestamp if existing else datetime.now()

    def run(self) -> Optional[Record]:
        while True:
            Console.clear()
            print(self.title)
            print("\n1 - Refeição")
            print("2 - Glicemia")
            print("3 - Carboidrato")
            print("4 - Insulina")
            print("5 - Data e Hora")
            print("0 - Voltar\n")

            self._print_summary()
            choice_raw = input("> ").strip()

            if choice_raw == "":
                if self.glucose is None:
                    print("\nA glicemia é obrigatória.")
                    Console.pause()
                    continue
                return self._build_record()

            if not choice_raw.isdigit():
                print("Valor inválido.")
                Console.pause()
                continue

            choice = int(choice_raw)
            if choice == 0:
                return None
            if choice == 1:
                self._set_meal()
            elif choice == 2:
                self._set_glucose()
            elif choice == 3:
                self._set_carbs()
            elif choice == 4:
                self._set_insulin_override()
            elif choice == 5:
                self._set_datetime()
            else:
                print("Valor inválido.")
                Console.pause()

    def _print_summary(self) -> None:
        default_meal = self.config.meals[self._default_meal_index()]
        meal_value = self._meal_display() if self.meal else default_meal
        glucose_value = (
            f"{self.glucose} mg/dL" if self.glucose is not None else "Pendente"
        )
        carbs_value = f"{self.carbs} g" if self.carbs is not None else "Nenhum"
        insulin_value = (
            f"{self.insulin_override} UI"
            if self.insulin_override is not None
            else "Unidades calculadas"
        )
        date_value = self.timestamp.strftime("%d/%m/%Y")
        time_value = self.timestamp.strftime("%H:%M")

        print("SUMÁRIO\n")
        print(f"Refeição: {meal_value}")
        print(f"Glicemia: {glucose_value}")
        print(f"Carboidrato: {carbs_value}")
        print(f"Insulina: {insulin_value}")
        print(f"Data: {date_value}")
        print(f"Hora: {time_value}\n")

    def _default_meal_index(self) -> int:
        if 0 <= self.config.default_meal_index < len(self.config.meals):
            return self.config.default_meal_index
        return len(self.config.meals) - 1

    def _meal_display(self) -> str:
        timing = self.timing or "Antes"
        suffix = "*" if timing == "Depois" else ""
        return f"{self.meal}{suffix}"

    def _set_meal(self) -> None:
        Console.clear()
        print("Selecione a refeição:\n")
        for index, meal in enumerate(self.config.meals, start=1):
            print(f"{index} - {meal}")
        print("0 - Voltar\n")

        default_option = self._default_meal_index() + 1
        choice = InputHelper.read_choice(
            "> ", 0, len(self.config.meals), default=default_option
        )
        if choice is None or choice == 0:
            return

        meal = self.config.meals[choice - 1]
        Console.clear()
        print("1 - Antes")
        print("2 - Depois")
        print("0 - Voltar\n")
        timing_choice = InputHelper.read_choice("> ", 0, 2, default=1)
        if timing_choice is None or timing_choice == 0:
            return

        self.meal = meal
        self.timing = "Antes" if timing_choice == 1 else "Depois"

    def _set_glucose(self) -> None:
        Console.clear()
        value = InputHelper.read_int("Glicemia (mg/dL): ", min_value=0, max_value=999)
        if value is not None:
            self.glucose = value

    def _set_carbs(self) -> None:
        Console.clear()
        value = InputHelper.read_int(
            "Carboidratos (g): ",
            min_value=0,
            max_value=999,
            allow_empty=True,
        )
        self.carbs = value

    def _set_insulin_override(self) -> None:
        Console.clear()
        value = InputHelper.read_int(
            "Insulina (UI): ",
            min_value=0,
            max_value=999,
            allow_empty=True,
        )
        self.insulin_override = value

    def _set_datetime(self) -> None:
        while True:
            Console.clear()
            print("1 - Data")
            print("2 - Hora")
            print("0 - Voltar\n")
            choice = InputHelper.read_choice("> ", 0, 2)
            if choice is None or choice == 0:
                return
            if choice == 1:
                self._set_date()
                return
            if choice == 2:
                self._set_time()
                return

    def _set_date(self) -> None:
        Console.clear()
        raw = input("Data (dia mês ano): ").strip()
        if raw == "":
            return
        parts = raw.split()
        if len(parts) > 3:
            print("Formato inválido.")
            Console.pause()
            return
        try:
            day = int(parts[0])
            month = int(parts[1]) if len(parts) > 1 else self.timestamp.month
            year = int(parts[2]) if len(parts) > 2 else self.timestamp.year
            self.timestamp = self.timestamp.replace(year=year, month=month, day=day)
        except (ValueError, IndexError):
            print("Data inválida.")
            Console.pause()

    def _set_time(self) -> None:
        Console.clear()
        raw = input("Hora (hora minuto): ").strip()
        if raw == "":
            return
        parts = raw.split()
        if len(parts) != 2:
            print("Formato inválido.")
            Console.pause()
            return
        try:
            hour = int(parts[0])
            minute = int(parts[1])
            self.timestamp = self.timestamp.replace(hour=hour, minute=minute)
        except ValueError:
            print("Hora inválida.")
            Console.pause()

    def _build_record(self) -> Record:
        meal = self.meal or self.config.meals[self._default_meal_index()]
        timing = self.timing or "Antes"
        insulin = self.calculator.calculate(
            meal, self.glucose or 0, self.carbs, self.insulin_override
        )
        return Record(
            meal=meal,
            timing=timing,
            glucose=self.glucose or 0,
            carbs=self.carbs,
            insulin=insulin,
            insulin_override=self.insulin_override,
            timestamp=self.timestamp,
        )


class App:
    def __init__(self) -> None:
        self.config_manager = ConfigManager()
        self.config = self.config_manager.load()
        self.calculator = InsulinCalculator(self.config)
        self.history = HistoryRepository(self.config.history_file)

    def reload_config(self) -> None:
        self.config = self.config_manager.load()
        self.calculator = InsulinCalculator(self.config)
        self.history = HistoryRepository(self.config.history_file)

    def run(self) -> None:
        option = -1
        while option != 0:
            Console.clear()
            print("=== PyCarbo ===\n")
            print("1 - Registrar Glicemia")
            print("2 - Gerenciar Histórico")
            print("3 - Configurações")
            print("0 - Sair\n")

            option = InputHelper.read_choice("> ", 0, 3, default=1)
            if option is None:
                continue
            if option == 1:
                self.register_glucose()
            elif option == 2:
                self.manage_history()
            elif option == 3:
                self.config_menu()
            elif option == 0:
                Console.clear()
                print("Encerrando programa...")

    def register_glucose(self) -> None:
        session = RegistrationSession(
            self.config, self.calculator, "=== REGISTRAR GLICEMIA ==="
        )
        record = session.run()
        if record is None:
            return
        self.history.append(record)
        Console.clear()
        print("=== REGISTRO SALVO ===\n")
        print(f"Refeição: {record.display_meal()}")
        print(f"Glicemia: {record.glucose} mg/dL")
        if record.carbs is not None:
            print(f"Carboidratos: {record.carbs} g")
        print(f"Insulina: {record.insulin} UI")
        print(f"Data: {record.timestamp.strftime('%d/%m/%Y')}")
        print(f"Hora: {record.timestamp.strftime('%H:%M')}")
        Console.pause()

    def manage_history(self) -> None:
        option = -1
        while option != 0:
            Console.clear()
            print("=== GERENCIAR HISTÓRICO ===\n")
            print("1 - Visualizar Histórico")
            print("2 - Editar Registro")
            print("3 - Apagar Registro")
            print("4 - Limpar Histórico")
            print("5 - Exportar Histórico")
            print("0 - Voltar\n")

            option = InputHelper.read_choice("> ", 0, 5)
            if option is None:
                continue
            if option == 1:
                self.view_history()
            elif option == 2:
                self.edit_record()
            elif option == 3:
                self.delete_record()
            elif option == 4:
                self.clear_history()
            elif option == 5:
                self.export_history()

    def view_history(self) -> None:
        records = self.history.load()
        Console.clear()
        print("=== HISTÓRICO ===\n")
        if not records:
            print("Nenhum registro encontrado.")
            Console.pause()
            return
        self._print_records(records)
        Console.pause()

    def edit_record(self) -> None:
        records = self.history.load()
        if not records:
            Console.clear()
            print("=== EDITAR REGISTRO ===\n")
            print("Nenhum registro encontrado.")
            Console.pause()
            return
        Console.clear()
        print("=== EDITAR REGISTRO ===\n")
        self._print_records(records, numbered=True)
        choice = InputHelper.read_int(
            "\nDigite o número do registro (0 para cancelar): ",
            min_value=0,
            max_value=len(records),
        )
        if choice is None or choice == 0:
            return
        record = records[choice - 1]
        session = RegistrationSession(
            self.config, self.calculator, "=== EDITAR REGISTRO ===", existing=record
        )
        updated = session.run()
        if updated is None:
            return
        records[choice - 1] = updated
        self.history.save_all(records)
        Console.clear()
        print("Registro atualizado com sucesso.")
        Console.pause()

    def delete_record(self) -> None:
        records = self.history.load()
        if not records:
            Console.clear()
            print("=== APAGAR REGISTRO ===\n")
            print("Nenhum registro encontrado.")
            Console.pause()
            return
        Console.clear()
        print("=== APAGAR REGISTRO ===\n")
        self._print_records(records, numbered=True)
        choice = InputHelper.read_int(
            "\nDigite o número do registro (0 para cancelar): ",
            min_value=0,
            max_value=len(records),
        )
        if choice is None or choice == 0:
            return
        records.pop(choice - 1)
        self.history.save_all(records)
        Console.clear()
        print("Registro apagado com sucesso.")
        Console.pause()

    def clear_history(self) -> None:
        Console.clear()
        print("=== LIMPAR HISTÓRICO ===\n")
        print("ATENÇÃO: Esta ação não pode ser desfeita!\n")
        confirm = InputHelper.read_choice("1 - Confirmar\n0 - Cancelar\n\n> ", 0, 1)
        if confirm == 1:
            self.history.save_all([])
            Console.clear()
            print("Histórico limpo com sucesso.")
            Console.pause()

    def export_history(self) -> None:
        records = self.history.load()
        if not records:
            Console.clear()
            print("=== EXPORTAR HISTÓRICO ===\n")
            print("Nenhum registro encontrado.")
            Console.pause()
            return
        Console.clear()
        print("=== EXPORTAR HISTÓRICO ===\n")
        print("1 - Mensal")
        print("2 - Anual")
        print("3 - Completo")
        print("0 - Voltar\n")
        option = InputHelper.read_choice("> ", 0, 3)
        if option is None or option == 0:
            return

        filtered: List[Record] = []
        default_name = "export_completo.csv"

        if option == 1:
            year = InputHelper.read_int("Ano (YYYY): ", min_value=1900, max_value=2100)
            month = InputHelper.read_int("Mês (1-12): ", min_value=1, max_value=12)
            if year is None or month is None:
                return
            filtered = [
                record
                for record in records
                if record.timestamp.year == year and record.timestamp.month == month
            ]
            default_name = f"export_{year:04d}-{month:02d}.csv"
        elif option == 2:
            year = InputHelper.read_int("Ano (YYYY): ", min_value=1900, max_value=2100)
            if year is None:
                return
            filtered = [record for record in records if record.timestamp.year == year]
            default_name = f"export_{year:04d}.csv"
        elif option == 3:
            filtered = records

        if not filtered:
            Console.clear()
            print("Nenhum registro encontrado para o filtro escolhido.")
            Console.pause()
            return

        output = input(f"Arquivo de exportação [ENTER para {default_name}]: ").strip()
        output_path = output or default_name
        self.history.export(filtered, output_path)
        Console.clear()
        print(f"Exportação concluída: {output_path}")
        Console.pause()

    def config_menu(self) -> None:
        option = -1
        while option != 0:
            Console.clear()
            print("=== CONFIGURAÇÕES ===\n")
            print("1 - Refeições")
            print("2 - Intervalos do Sistema Fixo")
            print("3 - Valores do Sistema Fixo")
            print("4 - Razões de Carboidrato")
            print("5 - Fator de Sensibilidade")
            print("6 - Glicemia Alvo")
            print("7 - Arquivo de Histórico")
            print("0 - Voltar\n")

            option = InputHelper.read_choice("> ", 0, 7)
            if option is None:
                continue
            if option == 1:
                self.edit_meals()
            elif option == 2:
                self.edit_fixed_intervals()
            elif option == 3:
                self.edit_fixed_values()
            elif option == 4:
                self.edit_carb_ratios()
            elif option == 5:
                self.edit_sensitivity()
            elif option == 6:
                self.edit_target_glucose()
            elif option == 7:
                self.edit_history_file()

    def edit_meals(self) -> None:
        option = -1
        while option != 0:
            Console.clear()
            print("=== REFEIÇÕES ===\n")
            for index, meal in enumerate(self.config.meals, start=1):
                print(f"{index} - {meal}")
            print("\n1 - Renomear refeição")
            print("2 - Adicionar refeição")
            print("3 - Remover refeição")
            print("0 - Voltar\n")

            option = InputHelper.read_choice("> ", 0, 3)
            if option is None:
                continue
            if option == 1:
                self.rename_meal()
            elif option == 2:
                self.add_meal()
            elif option == 3:
                self.remove_meal()

    def rename_meal(self) -> None:
        Console.clear()
        print("Selecione a refeição para renomear:\n")
        for index, meal in enumerate(self.config.meals, start=1):
            print(f"{index} - {meal}")
        print("0 - Voltar\n")
        choice = InputHelper.read_choice("> ", 0, len(self.config.meals))
        if choice is None or choice == 0:
            return
        old_name = self.config.meals[choice - 1]
        new_name = input("Novo nome: ").strip()
        if not new_name or new_name in self.config.meals:
            print("Nome inválido ou já existente.")
            Console.pause()
            return
        self.config.meals[choice - 1] = new_name
        if old_name in self.config.fixed_intervals:
            self.config.fixed_intervals[new_name] = self.config.fixed_intervals.pop(
                old_name
            )
        if old_name in self.config.fixed_values:
            self.config.fixed_values[new_name] = self.config.fixed_values.pop(old_name)
        if old_name in self.config.carb_ratios:
            self.config.carb_ratios[new_name] = self.config.carb_ratios.pop(old_name)
        self._persist_config()

    def add_meal(self) -> None:
        Console.clear()
        name = input("Nome da nova refeição: ").strip()
        if not name or name in self.config.meals:
            print("Nome inválido ou já existente.")
            Console.pause()
            return
        self.config.meals.append(name)
        base_meal = self.config.meals[0]
        self.config.fixed_intervals[name] = list(
            self.config.fixed_intervals.get(base_meal, [100, 130, 200])
        )
        self.config.fixed_values[name] = list(
            self.config.fixed_values.get(base_meal, [0, 4, 6, 8])
        )
        self.config.carb_ratios[name] = int(self.config.carb_ratios.get(base_meal, 15))
        self._persist_config()

    def remove_meal(self) -> None:
        if len(self.config.meals) <= 1:
            Console.clear()
            print("É necessário manter pelo menos uma refeição.")
            Console.pause()
            return
        Console.clear()
        print("Selecione a refeição para remover:\n")
        for index, meal in enumerate(self.config.meals, start=1):
            print(f"{index} - {meal}")
        print("0 - Voltar\n")
        choice = InputHelper.read_choice("> ", 0, len(self.config.meals))
        if choice is None or choice == 0:
            return
        meal = self.config.meals.pop(choice - 1)
        self.config.fixed_intervals.pop(meal, None)
        self.config.fixed_values.pop(meal, None)
        self.config.carb_ratios.pop(meal, None)
        if self.config.default_meal_index >= len(self.config.meals):
            self.config.default_meal_index = len(self.config.meals) - 1
        self._persist_config()

    def edit_fixed_intervals(self) -> None:
        meal = self._select_meal()
        if meal is None:
            return
        Console.clear()
        current = " ".join(str(x) for x in self.config.fixed_intervals.get(meal, []))
        raw = input(
            f"Intervalos atuais ({meal}): {current}\nNovo (separado por espaço): "
        ).strip()
        if raw == "":
            return
        try:
            values = [int(x) for x in raw.split()]
            if values != sorted(values) or not values:
                raise ValueError
            self.config.fixed_intervals[meal] = values
            expected = len(values) + 1
            current_values = list(self.config.fixed_values.get(meal, []))
            if len(current_values) < expected:
                filler = current_values[-1] if current_values else 0
                current_values.extend([filler] * (expected - len(current_values)))
            elif len(current_values) > expected:
                current_values = current_values[:expected]
            self.config.fixed_values[meal] = current_values
            self._persist_config()
        except ValueError:
            print("Intervalos inválidos.")
            Console.pause()

    def edit_fixed_values(self) -> None:
        meal = self._select_meal()
        if meal is None:
            return
        Console.clear()
        current = " ".join(str(x) for x in self.config.fixed_values.get(meal, []))
        raw = input(
            f"Valores atuais ({meal}): {current}\nNovo (separado por espaço): "
        ).strip()
        if raw == "":
            return
        try:
            values = [int(x) for x in raw.split()]
            expected = len(self.config.fixed_intervals.get(meal, [])) + 1
            if len(values) != expected:
                raise ValueError
            self.config.fixed_values[meal] = values
            self._persist_config()
        except ValueError:
            print("Valores inválidos.")
            Console.pause()

    def edit_carb_ratios(self) -> None:
        meal = self._select_meal()
        if meal is None:
            return
        Console.clear()
        current = self.config.carb_ratios.get(meal, 0)
        value = InputHelper.read_int(
            f"Razão atual ({meal}): {current}\nNova razão (g por UI): ",
            min_value=1,
            max_value=999,
        )
        if value is None:
            return
        self.config.carb_ratios[meal] = value
        self._persist_config()

    def edit_sensitivity(self) -> None:
        Console.clear()
        value = InputHelper.read_float(
            f"Fator atual: {self.config.sensitivity_factor}\nNovo fator: "
        )
        if value is None:
            return
        self.config.sensitivity_factor = value
        self._persist_config()

    def edit_target_glucose(self) -> None:
        Console.clear()
        value = InputHelper.read_float(
            f"Glicemia alvo atual: {self.config.target_glucose}\nNova glicemia alvo: "
        )
        if value is None:
            return
        self.config.target_glucose = value
        self._persist_config()

    def edit_history_file(self) -> None:
        Console.clear()
        current = self.config.history_file
        raw = input(f"Arquivo atual: {current}\nNovo arquivo: ").strip()
        if raw == "":
            return
        self.config.history_file = raw
        self._persist_config()
        self.history = HistoryRepository(self.config.history_file)

    def _persist_config(self) -> None:
        self.config_manager.save(self.config)
        self.reload_config()

    def _select_meal(self) -> Optional[str]:
        Console.clear()
        print("Selecione a refeição:\n")
        for index, meal in enumerate(self.config.meals, start=1):
            print(f"{index} - {meal}")
        print("0 - Voltar\n")
        choice = InputHelper.read_choice("> ", 0, len(self.config.meals))
        if choice is None or choice == 0:
            return None
        return self.config.meals[choice - 1]

    def _print_records(self, records: List[Record], numbered: bool = False) -> None:
        header = (
            "| Data       | Hora  | Refeição      | Glicemia | Carboidrato | Insulina |"
        )
        separator = (
            "| ---------- | ----- | ------------- | -------- | ----------- | -------- |"
        )
        print(header)
        print(separator)
        for index, record in enumerate(records, start=1):
            prefix = f"{index:>3}. " if numbered else ""
            carbs = "-" if record.carbs is None else f"{record.carbs} g"
            line = (
                f"| {record.timestamp.strftime('%d/%m/%Y')} | {record.timestamp.strftime('%H:%M')} | "
                f"{record.display_meal():<13} | {record.glucose:>6} | {carbs:<11} | "
                f"{record.insulin:>7} |"
            )
            print(f"{prefix}{line}")
