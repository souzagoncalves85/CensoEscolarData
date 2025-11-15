from helpers.database import get_all_users, get_all_instituicoes, get_user_by_id, get_instituicao_by_id

if __name__ == "__main__":
    try:
        users = get_all_users()
        insts = get_all_instituicoes()

        print("USERS COUNT:", len(users))
        for u in users:
            print(u)

        print('\nINSTITUICOES COUNT:', len(insts))
        for i in insts[:5]:
            print(i)

        if users:
            print('\nFIRST USER BY ID:', get_user_by_id(users[0]['id']))
        if insts:
            print('FIRST INSTITUICAO BY ID:', get_instituicao_by_id(insts[0]['id']))

    except Exception as e:
        print('Erro ao acessar o banco:', e)
