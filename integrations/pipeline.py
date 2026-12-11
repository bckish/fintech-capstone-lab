from kfp import compiler, dsl


@dsl.container_component
def train_model(artifact: dsl.Output[dsl.Model]):
    return dsl.ContainerSpec(image='synthetic-fraud:kserve-local',
        command=['python','-c'],
        args=['import json,sys,pathlib,model; p=pathlib.Path(sys.argv[1]); p.parent.mkdir(parents=True,exist_ok=True); p.write_text(json.dumps(model.train()))',artifact.path])


@dsl.component(base_image='python:3.11-slim')
def gate(artifact: dsl.Input[dsl.Model]) -> float:
    import json
    with open(artifact.path) as stream:
        score = json.load(stream)['metrics']['recall']
    if score < 0.85:
        raise ValueError('low recall')
    return score


@dsl.pipeline(name='synthetic-risk')
def pipeline():
    gate(artifact=train_model().outputs['artifact'])


if __name__ == '__main__':
    compiler.Compiler().compile(pipeline,'risk.yaml')
