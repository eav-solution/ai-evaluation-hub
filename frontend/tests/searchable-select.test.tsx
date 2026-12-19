import {fireEvent, render, screen} from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import {describe, expect, it, vi} from "vitest";

import {SearchableSelect} from "@/components/SearchableSelect";

describe("SearchableSelect", () => {
  it("opens a searchable list from a dropdown button", () => {
    render(
      <SearchableSelect
        options={["gpt-4o", "gpt-4o-mini", "claude-3"]}
        value=""
        onChange={() => {}}
        placeholder="Select model"
      />,
    );

    const trigger = screen.getByRole("button", {name: "Select model"});
    expect(trigger).toHaveAttribute("aria-expanded", "false");
    expect(screen.queryByRole("searchbox")).toBeNull();

    fireEvent.click(trigger);
    expect(trigger).toHaveAttribute("aria-expanded", "true");
    fireEvent.change(screen.getByRole("searchbox", {name: "Search models"}), {target: {value: "MINI"}});
    expect(screen.getByRole("option", {name: "gpt-4o-mini"})).toBeDefined();
    expect(screen.queryByRole("option", {name: "claude-3"})).toBeNull();
  });

  it("selects an option and reports it", () => {
    const onChange = vi.fn();
    render(
      <SearchableSelect
        options={["gpt-4o", "gpt-4o-mini"]}
        value=""
        onChange={onChange}
        placeholder="Select model"
      />,
    );
    fireEvent.click(screen.getByRole("button", {name: "Select model"}));
    fireEvent.change(screen.getByRole("searchbox", {name: "Search models"}), {target: {value: "mini"}});
    fireEvent.click(screen.getByRole("option", {name: "gpt-4o-mini"}));
    expect(onChange).toHaveBeenCalledWith("gpt-4o-mini");
  });

  it("shows the current value in the button", () => {
    render(
      <SearchableSelect options={["a", "b"]} value="a" onChange={() => {}} placeholder="M" />,
    );
    expect(screen.getByRole("button", {name: "a"})).toBeDefined();
  });

  it("offers a typed model ID that is not in the list, without picking it yet", () => {
    const onChange = vi.fn();
    render(
      <SearchableSelect options={["a", "b"]} value="" onChange={onChange} placeholder="M" />,
    );
    fireEvent.click(screen.getByRole("button", {name: "M"}));
    fireEvent.change(screen.getByRole("searchbox", {name: "Search models"}), {target: {value: " zzz "}});
    expect(screen.getAllByRole("option").map((option) => option.textContent)).toEqual(["Use “zzz”"]);
    expect(onChange).not.toHaveBeenCalled();

    fireEvent.click(screen.getByRole("option", {name: "Use “zzz”"}));
    expect(onChange).toHaveBeenCalledWith("zzz");
  });

  it("does not offer a typed ID twice when it is already a suggestion", () => {
    render(<SearchableSelect options={["gpt-4o"]} value="" onChange={() => {}} placeholder="M" />);
    fireEvent.click(screen.getByRole("button", {name: "M"}));
    fireEvent.change(screen.getByRole("searchbox", {name: "Search models"}), {target: {value: "gpt-4o"}});
    expect(screen.getAllByRole("option").map((option) => option.textContent)).toEqual(["gpt-4o"]);
  });

  it("Enter in the search box picks the first match without submitting the form", async () => {
    const user = userEvent.setup();
    const onChange = vi.fn();
    const onSubmit = vi.fn((event: React.FormEvent) => event.preventDefault());
    render(
      <form onSubmit={onSubmit}>
        <SearchableSelect options={["gpt-4o", "gpt-4o-mini"]} value="gpt-4o" onChange={onChange} />
      </form>,
    );

    await user.click(screen.getByRole("button", {name: "gpt-4o"}));
    await user.type(screen.getByRole("searchbox", {name: "Search models"}), "mini{Enter}");

    expect(onSubmit).not.toHaveBeenCalled();
    expect(onChange).toHaveBeenCalledWith("gpt-4o-mini");
    expect(screen.queryByRole("searchbox")).toBeNull();
  });

  it("Enter with no match uses the typed model ID without submitting", async () => {
    const user = userEvent.setup();
    const onChange = vi.fn();
    const onSubmit = vi.fn((event: React.FormEvent) => event.preventDefault());
    render(
      <form onSubmit={onSubmit}>
        <SearchableSelect options={["a"]} value="" onChange={onChange} placeholder="M" />
      </form>,
    );

    await user.click(screen.getByRole("button", {name: "M"}));
    await user.type(screen.getByRole("searchbox", {name: "Search models"}), "zzz{Enter}");

    expect(onSubmit).not.toHaveBeenCalled();
    expect(onChange).toHaveBeenCalledWith("zzz");
  });
});
