from typing import Annotated

import httpx
import typer
from loguru import logger

from py_connect_test.services.http import HttpTest
from py_connect_test.setup_logger import setup_logger

app = typer.Typer(help="HTTP connection test")


@app.callback(invoke_without_command=True)
def callback(ctx: typer.Context) -> None:
    if ctx.invoked_subcommand is None:
        typer.echo(ctx.get_help())


@app.command()
def test(
    insecure: Annotated[bool, typer.Option("-i", "--insecure", help="Bypass certificate checking")] = False,
    alerts: Annotated[bool, typer.Option("-a", "--alerts", help="Send an alert to WEBHOOK_URL")] = False,
) -> None:
    http_test = HttpTest(insecure=insecure)
    try:
        status_code = http_test.get_status_code()
        if status_code is None:
            raise typer.Exit(1)
        logger.success("Connected: {}", status_code)
        if alerts:
            logger.success("Alert response: {}", http_test.post_alerts().status_code)
    except httpx.HTTPStatusError as error:
        logger.error("HTTP request returned status {}", error.response.status_code)
        raise typer.Exit(1) from None
    except (httpx.RequestError, OSError, ValueError) as error:
        logger.error("Connectivity test failed ({})", type(error).__name__)
        raise typer.Exit(1) from None


def main() -> None:
    setup_logger()
    app()


if __name__ == "__main__":
    main()
