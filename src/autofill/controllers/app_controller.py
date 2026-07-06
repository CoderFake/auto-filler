from autofill.automation.browser_worker import BrowserWorker
from autofill.models.parser import parse_user_info
from autofill.models.settings_model import SettingsModel
from autofill.views.bridge import Bridge


class AppController:
    def __init__(
        self,
        view: Bridge,
        settings_model: SettingsModel,
        worker_factory=BrowserWorker,
    ):
        self.view = view
        self.settings_model = settings_model
        self._worker_factory = worker_factory
        self._worker = None

        view.populate(**settings_model.load())
        view.run_requested.connect(self._on_run_requested)

    def _on_run_requested(
        self, email: str, password: str, user_info_text: str, urls_text: str
    ) -> None:
        if not (email.strip() and password.strip() and user_info_text.strip() and urls_text.strip()):
            self.view.append_log("Error: email, password, user info, and urls are all required")
            return

        self.settings_model.save(
            email=email,
            password=password,
            urls_text=urls_text,
            user_info_text=user_info_text,
        )

        person = parse_user_info(user_info_text)
        person.email = email
        person.password = password

        urls = [line.strip() for line in urls_text.splitlines() if line.strip()]

        self.view.append_log(
            f"Parsed: {person.first_name} {person.last_name} | "
            f"instagram={person.instagram or '-'} tiktok={person.tiktok or '-'} "
            f"facebook={person.facebook or '-'} youtube={person.youtube or '-'} "
            f"twitter={person.twitter or '-'} website={person.website or '-'}"
        )

        self.view.set_running(True)
        self._worker = self._worker_factory(person, urls)
        self._worker.log.connect(self.view.append_log)
        self._worker.finished_all.connect(lambda: self.view.set_running(False))
        self._worker.start()
