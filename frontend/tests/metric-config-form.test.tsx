import {useState} from "react";
import {fireEvent, render, screen} from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import {describe, expect, it, vi} from "vitest";

import {MetricConfigForm} from "@/components/MetricConfigForm";
import type {Metric} from "@/lib/types";

const metric = {
  key: "test.configured",
  display_name: "Configured metric",
  config_schema: {
    type: "object",
    properties: {
      threshold: {
        title: "Threshold",
        anyOf: [
          {type: "number", minimum: 0, maximum: 1},
          {type: "null"},
        ],
      },
      include_reason: {type: "boolean", title: "Include reason"},
      rubric: {type: "string", title: "Rubric"},
      evaluation_fields: {
        type: "array",
        title: "Evaluation fields",
        items: {type: "string", enum: ["input", "actual_output", "context"]},
      },
      prompt_instructions: {
        type: "array",
        title: "Prompt instructions",
        items: {type: "string"},
      },
      expected_schema: {type: "object", title: "Expected schema"},
    },
  },
  default_config: {},
} as unknown as Metric;

describe("MetricConfigForm", () => {
  it("renders supported adapter metadata controls", () => {
    render(
      <MetricConfigForm
        metric={metric}
        value={{
          threshold: 0.5,
          include_reason: true,
          rubric: "Check quality",
          evaluation_fields: ["input"],
          prompt_instructions: ["Be concise", "Use JSON"],
          expected_schema: {type: "object", properties: {}},
        }}
        onChange={vi.fn()}
        onValidityChange={vi.fn()}
      />,
    );

    expect(screen.getByLabelText("Threshold")).toHaveAttribute("type", "number");
    expect(screen.getByLabelText("Include reason")).toHaveAttribute("type", "checkbox");
    expect(screen.getByLabelText("Rubric")).toHaveValue("Check quality");
    expect(screen.getByLabelText("Evaluation fields")).toHaveAttribute("multiple");
    expect(screen.getByLabelText("Prompt instructions")).toHaveValue("Be concise\nUse JSON");
    expect(screen.getByLabelText("Expected schema Advanced JSON")).toHaveValue(
      JSON.stringify({type: "object", properties: {}}, null, 2),
    );
  });

  it("keeps invalid Advanced JSON client-side and reports validity", () => {
    const onChange = vi.fn();
    const onValidityChange = vi.fn();
    render(
      <MetricConfigForm
        metric={metric}
        value={{expected_schema: {type: "object"}}}
        onChange={onChange}
        onValidityChange={onValidityChange}
      />,
    );

    const advanced = screen.getByLabelText("Expected schema Advanced JSON");
    fireEvent.change(advanced, {target: {value: "{"}});
    expect(screen.getByText("Enter valid JSON.")).toBeInTheDocument();
    expect(onValidityChange).toHaveBeenLastCalledWith(false);
    expect(onChange).not.toHaveBeenCalled();

    fireEvent.change(advanced, {target: {value: '{"type":"object"}'}});
    expect(screen.queryByText("Enter valid JSON.")).not.toBeInTheDocument();
    expect(onValidityChange).toHaveBeenLastCalledWith(true);
    expect(onChange).toHaveBeenLastCalledWith({expected_schema: {type: "object"}});
  });

  it("keeps typed newlines in a list field and reports the trimmed list", async () => {
    const user = userEvent.setup();
    const onChange = vi.fn();
    function Harness() {
      const [value, setValue] = useState<Record<string, unknown>>({});
      return (
        <MetricConfigForm
          metric={metric}
          value={value}
          onChange={(next) => {
            onChange(next);
            setValue(next);
          }}
          onValidityChange={vi.fn()}
        />
      );
    }
    render(<Harness />);

    const field = screen.getByLabelText("Prompt instructions");
    await user.type(field, "search{Enter}lookup ");

    expect(field).toHaveValue("search\nlookup ");
    expect(onChange).toHaveBeenLastCalledWith({prompt_instructions: ["search", "lookup"]});
  });

  it("renders Agentic adapter configuration controls from schema metadata", () => {
    const agentMetric = {
      ...metric,
      key: "test.agentic",
      config_schema: {
        type: "object",
        properties: {
          task: {anyOf: [{type: "string"}, {type: "null"}], title: "Task"},
          evaluation_params: {
            type: "array",
            title: "Evaluation params",
            items: {type: "string", enum: ["input_parameters", "output"]},
          },
          should_exact_match: {type: "boolean", title: "Should exact match"},
          should_consider_ordering: {type: "boolean", title: "Should consider ordering"},
          repetition_threshold: {type: "integer", title: "Repetition threshold"},
          similarity_threshold: {type: "number", title: "Similarity threshold"},
          check_tool_repetition: {type: "boolean", title: "Check tool repetition"},
          check_reasoning_stagnation: {type: "boolean", title: "Check reasoning stagnation"},
          check_call_graph_cycles: {type: "boolean", title: "Check call graph cycles"},
        },
      },
    } as Metric;

    render(
      <MetricConfigForm
        metric={agentMetric}
        value={{
          task: "Book the flight",
          evaluation_params: ["input_parameters"],
          should_exact_match: false,
          should_consider_ordering: true,
          repetition_threshold: 3,
          similarity_threshold: 0.85,
          check_tool_repetition: true,
          check_reasoning_stagnation: true,
          check_call_graph_cycles: true,
        }}
        onChange={vi.fn()}
        onValidityChange={vi.fn()}
      />,
    );

    expect(screen.getByLabelText("Task")).toHaveValue("Book the flight");
    expect(screen.getByLabelText("Evaluation params")).toHaveAttribute("multiple");
    expect(screen.getByLabelText("Should exact match")).toHaveAttribute("type", "checkbox");
    expect(screen.getByLabelText("Should consider ordering")).toBeChecked();
    expect(screen.getByLabelText("Repetition threshold")).toHaveAttribute("type", "number");
    expect(screen.getByLabelText("Similarity threshold")).toHaveAttribute("type", "number");
    expect(screen.getByLabelText("Check tool repetition")).toBeChecked();
    expect(screen.getByLabelText("Check reasoning stagnation")).toBeChecked();
    expect(screen.getByLabelText("Check call graph cycles")).toBeChecked();
  });
});

describe("MetricConfigForm schema details", () => {
  const detailed = {
    ...metric,
    key: "test.detailed",
    config_schema: {
      type: "object",
      properties: {
        threshold: {
          type: "number",
          title: "Threshold",
          exclusiveMinimum: 0,
          maximum: 1,
          description: "Highest passing score, from 0 to 1.",
        },
        mode: {type: "string", title: "Mode", enum: ["f1", "precision", "recall"]},
        task: {anyOf: [{type: "string", minLength: 1}, {type: "null"}], title: "Task"},
      },
    },
  } as unknown as Metric;

  it("renders enum fields as a select and shows field descriptions", () => {
    const onChange = vi.fn();
    render(
      <MetricConfigForm
        metric={detailed}
        value={{threshold: 0.5, mode: "f1"}}
        onChange={onChange}
        onValidityChange={vi.fn()}
      />,
    );

    const mode = screen.getByLabelText("Mode");
    expect(mode.tagName).toBe("SELECT");
    fireEvent.change(mode, {target: {value: "recall"}});
    expect(onChange).toHaveBeenLastCalledWith({threshold: 0.5, mode: "recall"});
    expect(screen.getByLabelText("Threshold")).toHaveAccessibleDescription(
      "Highest passing score, from 0 to 1.",
    );
  });

  it("flags numbers outside the schema bounds, including exclusiveMinimum", () => {
    const onValidityChange = vi.fn();
    render(
      <MetricConfigForm
        metric={detailed}
        value={{threshold: 0.5}}
        onChange={vi.fn()}
        onValidityChange={onValidityChange}
      />,
    );

    const threshold = screen.getByLabelText("Threshold");
    fireEvent.change(threshold, {target: {value: "0"}});
    expect(screen.getByText("Enter more than 0.")).toBeInTheDocument();
    expect(onValidityChange).toHaveBeenLastCalledWith(false);
    fireEvent.change(threshold, {target: {value: "1.5"}});
    expect(screen.getByText("Enter 1 or less.")).toBeInTheDocument();
    fireEvent.change(threshold, {target: {value: "0.7"}});
    expect(screen.queryByText(/Enter /)).not.toBeInTheDocument();
    expect(onValidityChange).toHaveBeenLastCalledWith(true);
  });

  it("leaves a cleared text field out instead of sending an empty string", () => {
    const onChange = vi.fn();
    render(
      <MetricConfigForm
        metric={detailed}
        value={{task: "Book the flight"}}
        onChange={onChange}
        onValidityChange={vi.fn()}
      />,
    );

    fireEvent.change(screen.getByLabelText("Task"), {target: {value: ""}});
    expect(onChange).toHaveBeenLastCalledWith({task: undefined});
    expect(JSON.stringify(onChange.mock.lastCall?.[0])).toBe("{}");
  });
});
