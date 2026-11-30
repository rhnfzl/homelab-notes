mock_provider "proxmox" {}

run "plan_fixture_guest" {
  command = plan

  assert {
    condition = (
      proxmox_virtual_environment_container.fixture.initialization[0].hostname == "example-service" &&
      proxmox_virtual_environment_container.fixture.unprivileged &&
      !proxmox_virtual_environment_container.fixture.started
    )
    error_message = "The plan must describe a stopped, unprivileged fixture guest."
  }
}
