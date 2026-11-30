"""Output-head-only tuning, including safely separating tied embeddings."""
import torch

def freeze_except_output_head(model):
    head=model.get_output_embeddings()
    embedding=model.get_input_embeddings()
    if head is None or not isinstance(head,torch.nn.Linear):
        raise ValueError('Expected a floating-point Linear output head.')
    if not head.weight.is_floating_point():
        raise ValueError('Head-only mode requires a floating-point checkpoint.')
    # Qwen2.5 shares embedding and output weights: cloning is essential, otherwise
    # updating the head silently updates the supposedly frozen token embeddings.
    if head.weight.data_ptr()==embedding.weight.data_ptr():
        head.weight=torch.nn.Parameter(head.weight.detach().clone())
    model.config.tie_word_embeddings=False
    for parameter in model.parameters():parameter.requires_grad_(False)
    for parameter in head.parameters():parameter.requires_grad_(True)
    allowed={id(p) for p in head.parameters()}
    names=[name for name,p in model.named_parameters() if p.requires_grad]
    assert names and all(id(p) in allowed for p in model.parameters() if p.requires_grad)
    return {'trainable_names':names,'trainable_parameters':sum(p.numel() for p in head.parameters()),'total_parameters':sum(p.numel() for p in model.parameters()),'tied_embeddings':False}
