1. Usuario se cadastra na plataforma.
2. usuario eh redirecionado para ver os produtos
3. Usuario adiciona produtos ao carrinho de compras. (notificacao de confirmacao toast ao invez de alet) "Produto adicionado ao carrinho com sucesso!"
4. Usuario finaliza compra e e redirecionado para a pagina acompanhamento de pedido ja com o pedido selecionado como parametro (A pagina de acompanhamento vai ser a pagina Worflow AI a outra pode excluir)
5. ao ser redirecionado envia para o recepcionista automaticamente e o recepcionista deve receber uma notificacao "Novo pedido recebido de [nome do usuario]"
6. Recepcionista confirma o pedido e envia para a cozinha. atualiza o status do pedido e notifica o usuario "Seu pedido #[numero do pedido] foi confirmado e está sendo preparado!"
7. Cozinha recebe o pedido e atualiza o status para "Em preparo". notifica o usuario "Seu pedido #[numero do pedido] está em preparo!"
8. Cozinha finaliza o pedido e atualiza o status para "Pronto para entrega". notifica o usuario "Seu pedido #[numero do pedido] está pronto para entrega!"
9. Recepcionista recebe a notificação que o pedido está pronto e organiza a entrega. notifica o usuario "Seu pedido #[numero do pedido] está a caminho!"
10. Usuario recebe o pedido e confirma o recebimento. atualiza o status para "Entregue". notifica o usuario "Seu pedido #[numero do pedido] foi entregue com sucesso! Aproveite sua refeição!"
11. Usuario pode avaliar o pedido e o serviço recebido. notifica o usuario "Obrigado por avaliar seu pedido #[numero do pedido]! Sua opinião é muito importante para nós."